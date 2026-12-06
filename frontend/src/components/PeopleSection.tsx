import { useEffect, useState } from 'react'
import { applyPeople, deletePerson, fetchPeople, savePerson, type Person } from '../api'
import { t } from '../i18n'

interface Draft {
  name: string
  nicknames: string
}

const toDraft = (p: Person): Draft => ({ name: p.name, nicknames: p.nicknames.join(', ') })
const splitNicknames = (text: string) => text.split(',').map((s) => s.trim()).filter(Boolean)

/** Discord-Teilnehmende echten Namen zuordnen. Neue Personen kommen mit der ersten Aufnahme dazu, in der sie
 *  sprechen; die Namen gelten für alle künftigen Discord-Aufnahmen. */
export default function PeopleSection() {
  const [people, setPeople] = useState<Person[] | null>(null)
  const [drafts, setDrafts] = useState<Record<string, Draft>>({})
  const [error, setError] = useState<string | null>(null)
  const [message, setMessage] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const [resummarize, setResummarize] = useState(false)

  const load = () =>
    fetchPeople()
      .then((list) => {
        setPeople(list)
        setDrafts(Object.fromEntries(list.map((p) => [p.discord_id, toDraft(p)])))
      })
      .catch((e: Error) => setError(e.message))

  useEffect(() => {
    load()
  }, [])

  const isDirty = (p: Person) => {
    const d = drafts[p.discord_id]
    return !!d && (d.name.trim() !== p.name || splitNicknames(d.nicknames).join(', ') !== p.nicknames.join(', '))
  }

  const run = async (action: () => Promise<void>) => {
    setBusy(true)
    setError(null)
    setMessage(null)
    try {
      await action()
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  const save = (p: Person) =>
    run(async () => {
      const d = drafts[p.discord_id]
      const updated = await savePerson(p.discord_id, d.name.trim(), splitNicknames(d.nicknames))
      setPeople((list) => list?.map((x) => (x.discord_id === p.discord_id ? updated : x)) ?? null)
      setDrafts((all) => ({ ...all, [p.discord_id]: toDraft(updated) }))
      setMessage(t('„{name}“ gespeichert', { name: updated.name || updated.discord_name }))
    })

  const remove = (p: Person) => {
    if (!window.confirm(t('„{name}“ aus der Liste entfernen? Bei der nächsten Aufnahme mit dieser Person erscheint wieder der Discord-Name.', { name: p.name || p.discord_name }))) return
    run(async () => {
      await deletePerson(p.discord_id)
      setPeople((list) => list?.filter((x) => x.discord_id !== p.discord_id) ?? null)
    })
  }

  const apply = () =>
    run(async () => {
      const result = await applyPeople(resummarize)
      setMessage(
        t('{n} Aufnahme(n) umbenannt', { n: result.renamed }) +
          (result.summaries_queued ? ' · ' + t('{n} Zusammenfassung(en) werden neu erstellt', { n: result.summaries_queued }) : '') +
          (result.skipped_running ? ' · ' + t('{n} laufende übersprungen', { n: result.skipped_running }) : ''),
      )
    })

  const anyDirty = people?.some(isDirty) ?? false

  return (
    <section className="panel settings-group">
      <header className="settings-head">
        <div>
          <h2>{t('Personen (Discord)')}</h2>
          <p className="hint">
            {t('Wer in einer Discord-Aufnahme spricht, erscheint hier. Mit einem echten Namen steht dieser künftig im Transkript; Name und Spitznamen helfen Whisper bei der Schreibweise und der Zusammenfassung bei der Zuordnung.')}
          </p>
        </div>
      </header>

      {!people && !error && <p className="hint">{t('Lade Personen …')}</p>}
      {people?.length === 0 && <p className="hint">{t('Noch niemand – die Liste füllt sich mit der ersten Discord-Aufnahme.')}</p>}

      <div className="settings-fields">
        {people?.map((p) => {
          const d = drafts[p.discord_id] ?? toDraft(p)
          const dirty = isDirty(p)
          const set = (patch: Partial<Draft>) => {
            setMessage(null)
            setDrafts((all) => ({ ...all, [p.discord_id]: { ...d, ...patch } }))
          }
          return (
            <div key={p.discord_id} className={`setting person${dirty ? ' changed' : ''}`}>
              <label className="setting-label" htmlFor={`person-${p.discord_id}`}>
                {p.discord_name || p.discord_id}
                {!p.name && <span className="setting-badge">{t('neu')}</span>}
              </label>
              <div className="setting-control person-inputs">
                <input id={`person-${p.discord_id}`} type="text" maxLength={80} placeholder={t('Echter Name')}
                  value={d.name} onChange={(e) => set({ name: e.target.value })} />
                <input type="text" placeholder={t('Spitznamen, durch Komma getrennt')}
                  value={d.nicknames} onChange={(e) => set({ nicknames: e.target.value })} />
                <button className="btn primary small" disabled={busy || !dirty} onClick={() => save(p)}>
                  {t('Speichern')}
                </button>
                <button className="link-button" disabled={busy} onClick={() => remove(p)}>
                  {t('Entfernen')}
                </button>
              </div>
              <span className="hint">{t('Discord-ID {id}', { id: p.discord_id })}</span>
            </div>
          )
        })}
      </div>

      {people && people.length > 0 && (
        <div className="people-apply">
          {error && <span className="error-text">{error}</span>}
          {message && <span className="ok-text">✓ {message}</span>}
          <label className="check">
            <input type="checkbox" checked={resummarize} onChange={(e) => setResummarize(e.target.checked)} />
            {t('Zusammenfassungen neu erstellen')}
          </label>
          <button className="btn ghost" disabled={busy || anyDirty} title={anyDirty ? t('Erst speichern') : undefined}
            onClick={apply}>
            {t('Auf vorhandene Discord-Aufnahmen anwenden')}
          </button>
        </div>
      )}
      {people?.length === 0 && error && <p className="error-text">{error}</p>}
    </section>
  )
}
