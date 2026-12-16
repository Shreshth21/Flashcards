import { useState } from 'react'
import { useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { IconCheck } from '../../components/icons'
import { NoteEditor } from '../../components/problem'
import { AskFirstCard, CardList, CheatSheet, CodeFiles, DesignStages, Diagrams, Recap } from '../../components/sd'
import { Button, ButtonLink, Card, CardHeader, CheckMark, ConfirmSheet, EmptyState, ListRow, Page, PageHeader, RowGroup, Segmented } from '../../components/ui'
import { sd, type ChapterDeck } from '../../content/sd'
import { useCards } from '../../data/hooks'
import { markChapterRead, unmarkChapterRead } from '../../data/sd'
import { formatInterval } from '../../srs/scheduler'

type Tab = 'recap' | 'cards' | 'cheat' | 'diagrams' | 'code' | 'design' | 'notes'

/** A chapter-deck page: an HLD chapter or building block, an LLD problem or pattern, or a Tech topic. */
export default function ChapterPage({ deck = sd }: { deck?: ChapterDeck }) {
  const { id: SD_DECK, cardsOf, chapterBySlug, useChapterContent } = deck
  const lld = deck.route === 'lld'
  const tech = deck.route === 'tech'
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
  const isProblem = lld && ch?.kind !== 'block'

  if (ch && content === undefined)
    return (
      <Page>
        <p className="text-body text-text-muted">Loading…</p>
      </Page>
    )
  if (ch && content === null && lld)
    return <NoWriteUp deck={deck} slug={slug} isProblem={isProblem} />
  if (!ch || !content)
    return (
      <Page>
        <EmptyState
          title={lld ? 'Not found' : 'Chapter not found'}
          action={
            <ButtonLink to="/browse" variant="secondary" className="self-start">
              {lld ? 'Back to the list' : 'Back to chapters'}
            </ButtonLink>
          }
        />
      </Page>
    )

  const c = content
  const tabs: { value: Tab; label: string }[] = [
    { value: 'recap', label: lld || tech ? 'Overview' : 'Recap' },
    // HLD: Recap, Cards, Diagrams, Design, Notes. LLD: Overview, Diagrams, Code, Cards, Notes. Tech: Overview, Cards, Cheat sheet, Notes.
    ...(lld ? [] : [{ value: 'cards' as const, label: `Cards · ${cardsOf(ch).length}` }]),
    ...(c.cheat?.length ? [{ value: 'cheat' as const, label: 'Cheat sheet' }] : []),
    ...(c.diagrams.length || deck.route === 'sd' ? [{ value: 'diagrams' as const, label: 'Diagrams' }] : []),
    ...(c.code ? [{ value: 'code' as const, label: 'Code' }] : []),
    ...(lld ? [{ value: 'cards' as const, label: `Cards · ${cardsOf(ch).length}` }] : []),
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
        subtitle={
          tech
            ? `${deck.chapterLabel(ch)} · ${cardsOf(ch).length} cards`
            : lld
            ? isProblem
              ? `${deck.chapterLabel(ch)} · Machine coding`
              : deck.chapterLabel(ch)
            : ch.kind === 'block'
              ? 'Building block'
              : `Chapter ${ch.number} · ${ch.kind === 'design' ? 'Design a system' : 'Concept'}`
        }
      />

      {read ? (
        <RowGroup>
          <ListRow
            leading={<CheckMark done />}
            title={`${isProblem ? 'Solved' : 'Read'} · ${learned}/${own.length} cards learned`}
            subtitle={dueIn !== null ? (dueIn <= 0 ? 'Cards due now' : `Next card in ${formatInterval(dueIn)}`) : undefined}
            trailing={
              <Button variant="ghost" muted size="sm" onClick={() => setUnmarkOpen(true)} className="-mr-3">
                Unmark
              </Button>
            }
          />
        </RowGroup>
      ) : (
        <Button block onClick={() => markChapterRead(slug, deck)}>
          <IconCheck size={18} /> {isProblem ? 'Mark solved' : 'Mark as read'} · adds {own.length} cards to review
        </Button>
      )}

      {c.lessons && c.lessons.length > 0 && (
        <RowGroup label={c.lessons.length > 1 ? 'Learn it in full' : undefined}>
          {c.lessons.map((l) => (
            <ListRow key={l.url} href={l.url} title={c.lessons!.length > 1 ? l.title : `Full lesson: ${l.title}`} />
          ))}
        </RowGroup>
      )}

      <div className="@4xl:hidden">
        <Segmented label="Section" value={tab} onChange={setTab} options={tabs.map((t) => ({ ...t, label: t.value === 'cards' ? 'Cards' : t.label }))} />
      </div>

      {/* Narrow (phone, tablet, beside the Browse list): one tab at a time. Wide page: recap, diagrams and notes on the left; cards and the design walkthrough on the right. */}
      <div className="grid grid-cols-1 gap-4 @4xl:grid-cols-2 @4xl:items-start @4xl:gap-6">
        <div className={`${tab === 'recap' || tab === 'notes' || tab === 'diagrams' || tab === 'cheat' ? 'flex' : 'hidden'} min-w-0 flex-col gap-4 @4xl:flex`}>
          {c.askFirst && c.askFirst.length > 0 && (
            <div className={`${show('recap')} flex-col @4xl:flex`}>
              <AskFirstCard items={c.askFirst} />
            </div>
          )}
          <div className={`${show('recap')} flex-col @4xl:flex`}>
            <Recap sections={c.recap} minutes={c.readMinutes} title={lld || tech ? 'Overview' : 'Recap'} />
          </div>
          {c.cheat && c.cheat.length > 0 && (
            <div className={`${show('cheat')} flex-col @4xl:flex`}>
              <CheatSheet rows={c.cheat} />
            </div>
          )}
          <div className={`${show('recap')} flex-col @4xl:flex`}>
            <Related deck={deck} slug={slug} usedIn={ch.usedIn} />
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
              placeholder={tech ? 'Anything worth remembering: your own project examples, gotchas' : 'Anything worth remembering from the book or your own reading'}
              empty={lld ? 'Add a note: what you would do differently next time' : tech ? 'Add a note: where you used this in your own work' : 'Add a note: something worth remembering from this chapter'}
            />
          </Card>
        </div>

        <div className={`${tab === 'recap' || tab === 'notes' || tab === 'diagrams' || tab === 'cheat' ? 'hidden' : 'flex'} min-w-0 flex-col gap-4 @4xl:flex`}>
          {c.code && (
            <section className={`${show('code')} flex-col gap-3 @4xl:order-2 @4xl:flex`}>
              <h2 className="hidden text-heading text-text @4xl:block">Code</h2>
              <CodeFiles code={c.code} />
            </section>
          )}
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
        title={isProblem ? 'Unmark as solved?' : 'Unmark as read?'}
        confirmLabel="Unmark"
        onConfirm={async () => {
          await unmarkChapterRead(slug, deck)
          setUnmarkOpen(false)
        }}
      >
        <p>Its cards leave your reviews. Their history is kept, so marking it again picks up where you left off.</p>
      </ConfirmSheet>
    </Page>
  )
}

/** A problem or chapter page with no write-up yet (LLD): the title, the solved mark, and a note. */
function NoWriteUp({ deck, slug, isProblem }: { deck: ChapterDeck; slug: string; isProblem: boolean }) {
  const ch = deck.chapterBySlug.get(slug)!
  const navigate = useNavigate()
  const location = useLocation()
  const cards = useCards(deck.id)
  const solved = !!cards?.get(slug)?.solved
  return (
    <Page>
      <PageHeader mode="detail" onBack={() => (location.key !== 'default' ? navigate(-1) : navigate('/browse'))} title={ch.title} subtitle={deck.chapterLabel(ch)} />
      <EmptyState
        title="Write-up coming"
        action={
          isProblem && (
            <Button variant={solved ? 'secondary' : 'primary'} onClick={() => (solved ? unmarkChapterRead(slug, deck) : markChapterRead(slug, deck))} className="self-start">
              {solved ? 'Solved · tap to unmark' : 'Mark solved'}
            </Button>
          )
        }
      >
        {isProblem ? 'Solve it on your laptop. Once you share your solution, its page and cards appear here.' : 'The explanation and cards for this one are on the way.'}
      </EmptyState>
    </Page>
  )
}

/** A block's "Used in" chapters, or a chapter's building blocks (LLD: a pattern's problems, a problem's patterns). Hidden when there are none. */
function Related({ deck, slug, usedIn }: { deck: ChapterDeck; slug: string; usedIn: { chapter: string; note: string }[] }) {
  const lld = deck.route === 'lld'
  const isBlock = usedIn.length > 0
  const rows = isBlock
    ? usedIn.flatMap((u) => {
        const ch = deck.chapterBySlug.get(u.chapter)
        return ch ? [{ to: ch.slug, tag: deck.chapterLabel(ch), title: ch.title, note: u.note }] : []
      })
    : deck.blocksUsedBy(slug).map(({ block, note }) => ({ to: block.slug, tag: lld ? deck.chapterLabel(block) : 'Block', title: block.title, note }))
  if (!rows.length) return null
  const noun = lld ? (isBlock ? 'problem' : 'Patterns used') : isBlock ? 'chapter' : 'Building blocks'
  return (
    <Card className="flex flex-col gap-1">
      <CardHeader title={isBlock ? `Used in · ${rows.length} ${noun}${rows.length === 1 ? '' : 's'}` : `${noun} · ${rows.length}`} />
      <div className="flex flex-col">
        {rows.map((r) => (
          <ListRow
            key={r.to}
            flush
            chevron={false}
            to={deck.chapterPath(r.to)}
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
