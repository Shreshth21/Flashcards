import { useState } from 'react'
import { useLocation } from 'react-router-dom'
import { BROWSE_STATE } from '../../components/browseList'
import { DeckHeader } from '../../components/DeckSwitcher'
import { CheckToggle, ChipGroup, ConfirmSheet, EmptyState, GroupHeader, ListRow, Page, RowCard, Button } from '../../components/ui'
import type { Chapter } from '../../content/chapterDeck'
import { COMPANIES, COMPANY_CAVEAT, TECH_GROUPS, NETWORKS_COURSE, inFocus, tech, type CompanyFocus } from '../../content/tech'
import { useCards } from '../../data/hooks'
import { markChapterRead, unmarkChapterRead } from '../../data/sd'

const FILTER = 'browse-tech-company'

function loadFilter(): CompanyFocus {
  try {
    const v = localStorage.getItem(FILTER)
    return v === 'product' || v === 'fintech' || v === 'service' ? v : 'all'
  } catch {
    return 'all'
  }
}

/** Tech browse: topics grouped by subject (Java, Spring, SQL…), filterable by the kind of company that asks them. */
export default function BrowseTech() {
  const cards = useCards(tech.id)
  const { pathname } = useLocation()
  const [company, setCompanyState] = useState<CompanyFocus>(loadFilter)
  const setCompany = (v: CompanyFocus) => {
    setCompanyState(v)
    try {
      localStorage.setItem(FILTER, v)
    } catch {
      /* storage unavailable: the filter just won't persist */
    }
  }
  const [unmarkFor, setUnmarkFor] = useState<Chapter | null>(null)
  const done = (c: Chapter) => !!cards?.get(c.slug)?.solved
  const label = COMPANIES.find((c) => c.id === company)?.label

  const meta = (ch: Chapter) => {
    const own = tech.cardsOf(ch)
    const matching = own.filter((k) => inFocus(k, company))
    if (company !== 'all') return `${matching.length} of ${own.length} cards asked at ${label}`
    if (!done(ch)) return `${own.length} cards`
    const learned = own.filter((k) => {
      const r = cards?.get(k.slug)?.lastRating
      return r && r !== 'again'
    }).length
    return `${learned}/${own.length} learned`
  }

  const row = (ch: Chapter) => {
    const isDone = done(ch)
    return (
      <ListRow
        key={ch.slug}
        to={tech.chapterPath(ch.slug)}
        state={BROWSE_STATE}
        current={pathname === tech.chapterPath(ch.slug)}
        chevron={false}
        title={ch.title}
        subtitle={meta(ch)}
        before={
          <CheckToggle
            done={isDone}
            onClick={() => (isDone ? setUnmarkFor(ch) : markChapterRead(ch.slug, tech))}
            label={isDone ? `${ch.title}: read. Tap to unmark` : `Mark ${ch.title} as read`}
          />
        }
      />
    )
  }

  const groups = TECH_GROUPS.map((g) => ({
    g,
    all: tech.chapters.filter((c) => c.group === g),
  })).map(({ g, all }) => ({ g, all, items: company === 'all' ? all : all.filter((c) => tech.cardsOf(c).some((k) => inFocus(k, company))) }))

  return (
    <Page>
      <DeckHeader title="Browse" />
      <div className="flex flex-col gap-2">
        <ChipGroup
          label="Asked at"
          value={company}
          onChange={setCompany}
          options={[{ value: 'all', label: 'All companies' }, ...COMPANIES.map((c) => ({ value: c.id, label: c.label }))]}
        />
        <p className="text-small text-text-muted">{COMPANY_CAVEAT}</p>
      </div>

      <div className="flex flex-col gap-5">
        {groups.map(({ g, all, items }) => {
          if (!items.length) return null
          const read = all.filter(done).length
          return (
            <section key={g} className="flex flex-col gap-2">
              <GroupHeader title={g} meta={`${read}/${all.length}`} progress={all.length ? read / all.length : 0} progressLabel={`${g}: read`} />
              <RowCard>
                {g === 'Networks' && <ListRow href={NETWORKS_COURSE} tone="accent" title="Learn networks from scratch" subtitle="11 illustrated lessons on learn.shreshthverma.com" />}
                {items.map(row)}
              </RowCard>
            </section>
          )
        })}
        {groups.every((x) => !x.items.length) && (
          <EmptyState
            title="No topics match"
            action={
              <Button variant="secondary" onClick={() => setCompany('all')} className="self-start">
                Show all companies
              </Button>
            }
          >
            No cards carry that tag yet.
          </EmptyState>
        )}
      </div>

      <ConfirmSheet
        open={!!unmarkFor}
        onClose={() => setUnmarkFor(null)}
        title={`Unmark ${unmarkFor?.title ?? ''} as read?`}
        confirmLabel="Unmark"
        onConfirm={async () => {
          if (unmarkFor) await unmarkChapterRead(unmarkFor.slug, tech)
          setUnmarkFor(null)
        }}
      >
        <p>Its cards leave your reviews. Their history is kept, so marking it again picks up where you left off.</p>
      </ConfirmSheet>
    </Page>
  )
}
