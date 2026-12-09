import { useState } from 'react'
import { useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { IconCheck } from '../../components/icons'
import { NoteEditor } from '../../components/problem'
import { CardList, DesignStages, Diagrams, Recap } from '../../components/sd'
import { Button, ButtonLink, Card, CardHeader, CheckMark, ConfirmSheet, EmptyState, ListRow, Page, PageHeader, RowGroup, Segmented } from '../../components/ui'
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

  if (ch && content === undefined)
    return (
      <Page>
        <p className="text-body text-text-muted">Loading…</p>
      </Page>
    )
  if (!ch || !content)
    return (
      <Page>
        <EmptyState
          title="Chapter not found"
          action={
            <ButtonLink to="/browse" variant="secondary" className="self-start">
              Back to chapters
            </ButtonLink>
          }
        />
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
    <Page>
      <PageHeader
        mode="detail"
        onBack={back}
        title={ch.title}
        subtitle={ch.kind === 'block' ? 'Building block' : `Chapter ${ch.number} · ${ch.kind === 'design' ? 'Design a system' : 'Concept'}`}
      />

      {read ? (
        <RowGroup>
          <ListRow
            leading={<CheckMark done />}
            title={`Read · ${learned}/${own.length} cards learned`}
            subtitle={dueIn !== null ? (dueIn <= 0 ? 'Cards due now' : `Next card in ${formatInterval(dueIn)}`) : undefined}
            trailing={
              <Button variant="ghost" muted size="sm" onClick={() => setUnmarkOpen(true)} className="-mr-3">
                Unmark
              </Button>
            }
          />
        </RowGroup>
      ) : (
        <Button block onClick={() => markChapterRead(slug)}>
          <IconCheck size={18} /> Mark as read · adds {own.length} cards to review
        </Button>
      )}

      <div className="@4xl:hidden">
        <Segmented label="Section" value={tab} onChange={setTab} options={tabs.map((t) => ({ ...t, label: t.value === 'cards' ? 'Cards' : t.label }))} />
      </div>

      {/* Narrow (phone, tablet, beside the Browse list): one tab at a time. Wide page: recap, diagrams and notes on the left; cards and the design walkthrough on the right. */}
      <div className="grid grid-cols-1 gap-4 @4xl:grid-cols-2 @4xl:items-start @4xl:gap-6">
        <div className={`${tab === 'recap' || tab === 'notes' || tab === 'diagrams' ? 'flex' : 'hidden'} min-w-0 flex-col gap-4 @4xl:flex`}>
          <div className={`${show('recap')} flex-col @4xl:flex`}>
            <Recap sections={c.recap} minutes={c.readMinutes} />
          </div>
          <div className={`${show('recap')} flex-col @4xl:flex`}>
            <Related slug={slug} usedIn={ch.usedIn} />
          </div>
          {c.credit && (
            <p className={`${show('recap')} px-1 text-small text-text-muted @4xl:flex`}>
              <a href={c.credit.url} target="_blank" rel="noreferrer" className="underline decoration-border-strong underline-offset-2 hover:text-text">
                {c.credit.text}
              </a>
            </p>
          )}
          <div className={`${show('diagrams')} flex-col @4xl:flex`}>
            <Diagrams diagrams={c.diagrams} selected={diagram} onSelect={setDiagram} />
          </div>
          <Card className={`${show('notes')} flex-col gap-3 @4xl:flex`}>
            <CardHeader title="My notes" />
            <NoteEditor
              key={row?.note ?? ''}
              slug={slug}
              note={row?.note}
              deck={SD_DECK}
              label="My note"
              placeholder="Anything worth remembering from the book or your own reading"
              empty="Add a note: something worth remembering from this chapter"
            />
          </Card>
        </div>

        <div className={`${tab === 'recap' || tab === 'notes' || tab === 'diagrams' ? 'hidden' : 'flex'} min-w-0 flex-col gap-4 @4xl:flex`}>
          {c.design && (
            <section className={`${show('design')} flex-col gap-3 @4xl:order-3 @4xl:flex`}>
              <div className="flex flex-col gap-1">
                <h2 className="text-heading text-text">Design walkthrough</h2>
                <p className="text-body text-text-muted">"{c.design.prompt}" Talk through each stage before revealing it.</p>
              </div>
              <DesignStages
                content={c}
                design={c.design}
                revealed={stages}
                onReveal={() => setStages((s) => s + 1)}
                footer={
                  <Button variant="ghost" size="sm" onClick={() => setStages(0)} className="-ml-3 self-start">
                    Start over
                  </Button>
                }
              />
            </section>
          )}
          <div className={`${show('cards')} flex-col @4xl:order-1 @4xl:flex`}>
            <CardList content={c} onDiagram={openDiagram} />
          </div>
        </div>
      </div>

      <ConfirmSheet
        open={unmarkOpen}
        onClose={() => setUnmarkOpen(false)}
        title="Unmark as read?"
        confirmLabel="Unmark"
        onConfirm={async () => {
          await unmarkChapterRead(slug)
          setUnmarkOpen(false)
        }}
      >
        <p>Its cards leave your reviews. Their history is kept, so marking it again picks up where you left off.</p>
      </ConfirmSheet>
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
    <Card className="flex flex-col gap-1">
      <CardHeader title={isBlock ? `Used in · ${rows.length} chapter${rows.length === 1 ? '' : 's'}` : `Building blocks · ${rows.length}`} />
      <div className="flex flex-col">
        {rows.map((r) => (
          <ListRow
            key={r.to}
            flush
            wrap
            chevron={false}
            to={`/sd/${r.to}`}
            title={
              <>
                <span className="mr-2 text-small text-text-muted">{r.tag}</span>
                <span className="font-semibold">{r.title}</span>
              </>
            }
            subtitle={<span className="text-text-2">{r.note}</span>}
          />
        ))}
      </div>
    </Card>
  )
}
