import { useState } from 'react'
import { Link, useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { IconBack, IconCheck } from '../../components/icons'
import { NoteEditor } from '../../components/problem'
import { CardList, DesignStages, Diagrams, Recap } from '../../components/sd'
import { Page, Segmented, Sheet } from '../../components/ui'
import { SD_DECK, blocksUsedBy, cardsOf, chapterBySlug, chapterLabel, useChapterContent } from '../../content/sd'
import { useCards } from '../../data/hooks'
import { markChapterRead, unmarkChapterRead } from '../../data/sd'
import { formatInterval } from '../../srs/scheduler'

type Tab = 'recap' | 'cards' | 'diagrams' | 'design' | 'notes'

export default function ChapterPage() {
  const { slug = '' } = useParams()
  const [params, setParams] = useSearchParams()
  const navigate = useNavigate()
  const location = useLocation()
  const ch = chapterBySlug.get(slug)
  const cards = useCards(SD_DECK)
  const [unmarkOpen, setUnmarkOpen] = useState(false)
  const [diagram, setDiagram] = useState<string>()
  const [stages, setStages] = useState(0)
  const content = useChapterContent(ch ? slug : undefined)

  if (ch && content === undefined) return <Page><p className="text-muted">Loading…</p></Page>
  if (!ch || !content)
    return (
      <Page>
        <p className="text-muted">Chapter not found.</p>
        <Link to="/browse" className="text-accent">
          Back to chapters
        </Link>
      </Page>
    )

  const c = content
  const tabs: { value: Tab; label: string }[] = [
    { value: 'recap', label: 'Recap' },
    { value: 'cards', label: `Cards · ${c.cards.length}` },
    { value: 'diagrams', label: 'Diagrams' },
    ...(c.design ? [{ value: 'design' as const, label: 'Design' }] : []),
    { value: 'notes', label: 'Notes' },
  ]
  const p = params.get('tab') as Tab | null
  const tab: Tab = tabs.some((t) => t.value === p) ? p! : 'recap'
  const setTab = (t: Tab) => setParams(t === 'recap' ? {} : { tab: t }, { replace: true })

  const row = cards?.get(slug)
  const read = !!row?.solved
  const own = cardsOf(ch).map((k) => cards?.get(k.slug))
  const learned = own.filter((k) => k?.lastRating && k.lastRating !== 'again').length
  const nextDue = own.filter((k) => k?.solved && k.fsrs).map((k) => k!.fsrs!.due).sort((a, b) => a - b)[0]
  const dueIn = nextDue !== undefined ? (nextDue - Date.now()) / 86_400_000 : null
  const back = () => (location.key !== 'default' ? navigate(-1) : navigate('/browse'))
  const openDiagram = (id: string) => {
    setDiagram(id)
    setTab('diagrams')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const show = (t: Tab) => (tab === t ? 'flex' : 'hidden')

  return (
    <Page className="gap-3.5">
      <div className="flex items-center gap-3">
        <button type="button" onClick={back} aria-label="Back" className="flex h-11 w-11 flex-none items-center justify-center rounded-full bg-surface text-ink-2">
          <IconBack size={20} />
        </button>
        <div className="flex min-w-0 flex-1 flex-col">
          <span className="text-[15px] leading-snug font-semibold">{ch.title}</span>
          <span className="text-xs text-muted">
            {ch.kind === 'block' ? 'Building block' : `Chapter ${ch.number} · ${ch.kind === 'design' ? 'Design a system' : 'Concept'}`}
          </span>
        </div>
      </div>

      {read ? (
        <div className="flex items-center gap-3 rounded-xl border border-line bg-surface px-3.5 py-2.5">
          <span className="flex h-6 w-6 items-center justify-center rounded-full bg-easy text-bg">
            <IconCheck size={14} strokeWidth={3} />
          </span>
          <span className="flex-1 text-sm">
            Read · {learned}/{own.length} cards learned
            {dueIn !== null && <span className="text-muted"> · {dueIn <= 0 ? 'cards due now' : `next card in ${formatInterval(dueIn)}`}</span>}
          </span>
          <button type="button" onClick={() => setUnmarkOpen(true)} className="h-10 px-2 text-[13px] text-muted">
            Unmark
          </button>
        </div>
      ) : (
        <button type="button" onClick={() => markChapterRead(slug)} className="flex h-12 items-center justify-center gap-2 rounded-xl bg-accent font-semibold text-bg">
          <IconCheck size={18} strokeWidth={2.6} /> Mark as read · adds {own.length} cards to review
        </button>
      )}

      <div className="lg:hidden">
        <Segmented label="Section" value={tab} onChange={setTab} options={tabs.map((t) => ({ ...t, label: t.value === 'cards' ? 'Cards' : t.label }))} />
      </div>

      {/* Phone: one tab at a time. Laptop: recap, diagrams and notes on the left; cards and the design walkthrough on the right. */}
      <div className="grid grid-cols-[minmax(0,1fr)] gap-4 lg:grid-cols-2 lg:items-start lg:gap-6 [&>*]:min-w-0">
        <div className={`${tab === 'recap' || tab === 'notes' || tab === 'diagrams' ? 'flex' : 'hidden'} flex-col gap-4 lg:flex`}>
          <div className={`${show('recap')} flex-col lg:flex`}>
            <Recap sections={c.recap} minutes={c.readMinutes} />
          </div>
          <div className={`${show('recap')} flex-col lg:flex`}>
            <Related slug={slug} usedIn={ch.usedIn} />
          </div>
          {c.credit && (
            <p className={`${show('recap')} m-0 px-1 text-xs text-muted lg:flex`}>
              <a href={c.credit.url} target="_blank" rel="noreferrer" className="underline decoration-line-2 underline-offset-2 hover:text-ink">
                {c.credit.text}
              </a>
            </p>
          )}
          <div className={`${show('diagrams')} flex-col lg:flex`}>
            <Diagrams diagrams={c.diagrams} selected={diagram} onSelect={setDiagram} />
          </div>
          <section className={`${show('notes')} flex-col gap-2 rounded-[18px] border border-line bg-surface p-4 lg:flex`}>
            <h2 className="m-0 text-[15px] font-semibold">My notes</h2>
            <NoteEditor
              key={row?.note ?? ''}
              slug={slug}
              note={row?.note}
              deck={SD_DECK}
              label="My note"
              placeholder="Anything worth remembering from the book or your own reading"
              empty="Add a note: something worth remembering from this chapter"
            />
          </section>
        </div>

        <div className={`${tab === 'recap' || tab === 'notes' || tab === 'diagrams' ? 'hidden' : 'flex'} flex-col gap-4 lg:flex`}>
          {c.design && (
            <section className={`${show('design')} flex-col gap-3 lg:order-3 lg:flex`}>
              <div className="flex flex-col gap-1">
                <h2 className="m-0 text-[17px] font-semibold">Design walkthrough</h2>
                <p className="m-0 text-sm text-muted">"{c.design.prompt}" Talk through each stage before revealing it.</p>
              </div>
              <DesignStages
                content={c}
                design={c.design}
                revealed={stages}
                onReveal={() => setStages((s) => s + 1)}
                footer={
                  <button type="button" onClick={() => setStages(0)} className="h-10 self-start text-[13px] font-semibold text-accent">
                    Start over
                  </button>
                }
              />
            </section>
          )}
          <div className={`${show('cards')} flex-col lg:order-1 lg:flex`}>
            <CardList content={c} onDiagram={openDiagram} />
          </div>
        </div>
      </div>

      <Sheet open={unmarkOpen} onClose={() => setUnmarkOpen(false)} title="Unmark as read?">
        <p className="mt-0 text-sm text-ink-2">Its cards leave your reviews. Their history is kept, so marking it again picks up where you left off.</p>
        <div className="flex flex-col gap-2 pb-2">
          <button
            type="button"
            onClick={async () => {
              await unmarkChapterRead(slug)
              setUnmarkOpen(false)
            }}
            className="h-12 rounded-xl bg-[#3A1A1C] font-semibold text-[#FFB3B5]"
          >
            Unmark
          </button>
          <button type="button" onClick={() => setUnmarkOpen(false)} className="h-12 text-sm text-muted">
            Cancel
          </button>
        </div>
      </Sheet>
    </Page>
  )
}

/** A block's "Used in" chapters, or a chapter's building blocks. Hidden when there are none. */
function Related({ slug, usedIn }: { slug: string; usedIn: { chapter: string; note: string }[] }) {
  const isBlock = usedIn.length > 0
  const rows = isBlock
    ? usedIn.flatMap((u) => {
        const ch = chapterBySlug.get(u.chapter)
        return ch ? [{ to: ch.slug, tag: chapterLabel(ch), title: ch.title, note: u.note }] : []
      })
    : blocksUsedBy(slug).map(({ block, note }) => ({ to: block.slug, tag: 'Block', title: block.title, note }))
  if (!rows.length) return null
  return (
    <section className="flex flex-col gap-2 rounded-[18px] border border-line bg-surface p-4">
      <h2 className="m-0 text-[15px] font-semibold">{isBlock ? `Used in · ${rows.length} chapter${rows.length === 1 ? '' : 's'}` : `Building blocks · ${rows.length}`}</h2>
      <ul className="m-0 flex list-none flex-col p-0">
        {rows.map((r) => (
          <li key={r.to} className="border-t border-line first:border-t-0">
            <Link to={`/sd/${r.to}`} className="flex flex-col gap-0.5 py-2.5 hover:text-ink">
              <span className="text-[14px] leading-snug font-semibold">
                <span className="mr-1.5 font-mono text-xs font-normal text-muted">{r.tag}</span>
                {r.title}
              </span>
              <span className="text-[13px] leading-snug text-ink-2">{r.note}</span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  )
}
