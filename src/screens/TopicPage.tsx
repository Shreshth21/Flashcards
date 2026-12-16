import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { ButtonLink, Card, CardHeader, EmptyState, ListRow, Page, PageHeader, RowCard, SectionLabel } from '../components/ui'
import { categories } from '../content'
import { overviews, patternsForCategory, readMinutes } from '../content/overviews'

const Bullets = ({ title, items }: { title: string; items: string[] }) => (
  <section className="flex flex-col gap-2">
    <SectionLabel>{title}</SectionLabel>
    <ul className="flex list-disc flex-col gap-1 pl-5 text-body text-text">
      {items.map((x) => (
        <li key={x}>{x}</li>
      ))}
    </ul>
  </section>
)

/** Quick recap of one DSA category: the idea, costs, what to remember, and its patterns. */
export default function TopicPage() {
  const { id = '' } = useParams()
  const cat = categories.find((c) => c.id === id)
  const o = overviews[id]
  const navigate = useNavigate()
  const location = useLocation()
  const back = () => (location.key !== 'default' ? navigate(-1) : navigate('/browse'))

  if (!cat || !o)
    return (
      <Page>
        <EmptyState
          title="Unknown topic"
          action={
            <ButtonLink to="/browse" variant="secondary" className="self-start">
              All problems
            </ButtonLink>
          }
        />
      </Page>
    )

  return (
    <Page>
      <PageHeader mode="detail" onBack={back} title={cat.name} subtitle={`Overview · ${readMinutes(o)} min`} />
      <Card as="article" className="flex flex-col gap-5">
        <p className="text-body text-text">{o.intro}</p>
        <section className="flex flex-col gap-2">
          <SectionLabel>Costs</SectionLabel>
          <dl className="flex flex-col divide-y divide-border">
            {o.costs.map(([k, v]) => (
              <div key={k} className="flex items-baseline justify-between gap-4 py-2 first:pt-0 last:pb-0">
                <dt className="text-body text-text-2">{k}</dt>
                <dd className="text-right font-mono text-body text-text">{v}</dd>
              </div>
            ))}
          </dl>
        </section>
        <Bullets title="Remember" items={o.remember} />
        {o.notes && <Bullets title="From your notes" items={o.notes} />}
        {o.java && (
          <section className="flex flex-col gap-2">
            <SectionLabel>Java</SectionLabel>
            <dl className="flex flex-col gap-2">
              {o.java.map(([k, v]) => (
                <div key={k} className="flex flex-col">
                  <dt className="text-small text-text-muted">{k}</dt>
                  <dd className="font-mono text-small break-words text-text">{v}</dd>
                </div>
              ))}
            </dl>
          </section>
        )}
      </Card>
      <div className="flex flex-col gap-2">
        <CardHeader title="Patterns" />
        <RowCard>
          {patternsForCategory(id).map((p) => (
            <ListRow key={p.id} to={`/pattern/${p.id}`} title={p.name} />
          ))}
        </RowCard>
      </div>
    </Page>
  )
}
