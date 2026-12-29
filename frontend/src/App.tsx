
import { useEffect, useState } from 'react';

type Practice = {
  id:number; slug:string; name:string; region:string; language:string;
  cultural_context:string; traditional_claim:string; ingredients:string;
  evidence_summary:string; evidence_level:string; limitations:string;
  safety_notes:string; sources_json:string; review_status:string; story_consent:boolean;
};
const API = 'http://127.0.0.1:8000';

export default function App() {
  const [items,setItems] = useState<Practice[]>([]);
  const [query,setQuery] = useState('');
  const [selected,setSelected] = useState<Practice|null>(null);
  const [question,setQuestion] = useState('');
  const [answer,setAnswer] = useState<any>(null);
  const [loading,setLoading] = useState(false);
  const [error,setError] = useState('');

  async function load(q='') {
    setError('');
    try {
      const res = await fetch(`${API}/api/practices?q=${encodeURIComponent(q)}`);
      if (!res.ok) throw new Error('Backend response error');
      setItems(await res.json());
    } catch { setError('Could not connect to API. Start the backend at http://127.0.0.1:8000'); }
  }
  useEffect(()=>{ load(); },[]);
  async function ask() {
    if (!question.trim()) return;
    setLoading(true); setAnswer(null);
    try {
      const res = await fetch(`${API}/api/ask`, {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question})});
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Request failed');
      setAnswer(data);
    } catch(e:any) { setError(e.message || 'Could not submit question'); }
    finally { setLoading(false); }
  }

  return <div className="page">
    <header className="hero">
      <div className="brand">NANI <span>AI</span></div>
      <div className="eyebrow">CULTURE • KNOWLEDGE • EVIDENCE</div>
      <h1>Every generation has knowledge.<br/><em>Every claim deserves evidence.</em></h1>
      <p>A digital archive connecting cultural health traditions with research, context, and responsible evidence exploration.</p>
      <div className="notice">Educational prototype only. Not medical advice, diagnosis, or treatment guidance.</div>
    </header>

    <main>
      <section className="section">
        <div className="sectionHead"><div><div className="eyebrow">01 / PRESERVE</div><h2>Culture Archive</h2></div><span className="count">{items.length} records</span></div>
        <input className="search" value={query} placeholder="Search practices, ingredients, region…" onChange={e=>{setQuery(e.target.value);load(e.target.value)}}/>
        {error && <p className="error">{error}</p>}
        <div className="cards">
          {items.map(p=><button className="practice" key={p.slug} onClick={()=>setSelected(p)}>
            <div className="tag">{p.review_status}</div><h3>{p.name}</h3><p>{p.region} · {p.language}</p><div className="read">Explore record ↗</div>
          </button>)}
        </div>
        {selected && <div className="detail">
          <button className="close" onClick={()=>setSelected(null)}>Close ×</button>
          <h2>{selected.name}</h2><p className="muted">{selected.region} · {selected.language}</p>
          <h4>Cultural context</h4><p>{selected.cultural_context}</p>
          <h4>Traditional claim (not established fact)</h4><p>{selected.traditional_claim}</p>
          <h4>Ingredients / components</h4><p>{selected.ingredients}</p>
          <h4>Scientific evidence</h4><p>{selected.evidence_summary}</p><p><b>Evidence level:</b> {selected.evidence_level}</p>
          <h4>Limitations</h4><p>{selected.limitations}</p>
          <h4>Safety information</h4><p>{selected.safety_notes}</p>
          <p className="tag">{selected.review_status}</p>
        </div>}
      </section>

      <section className="section explorer">
        <div className="eyebrow">02 / INVESTIGATE</div><h2>Evidence Explorer</h2>
        <p>Ask about a tradition. This starter version retrieves curated records and displays their evidence fields rather than inventing medical answers.</p>
        <div className="askrow"><input value={question} onChange={e=>setQuestion(e.target.value)} placeholder="Ask about a cultural practice…"/><button onClick={ask} disabled={loading}>{loading?'Searching…':'Explore'}</button></div>
        {answer && <div className="answer"><p>{answer.answer}</p><small>{answer.mode}</small>{answer.matches.map((m:any,i:number)=><article key={i}><h3>{m.name}</h3><p><b>Claim:</b> {m.claim}</p><p><b>Evidence:</b> {m.evidence}</p><p><b>Limitations:</b> {m.limitations}</p><p><b>Safety:</b> {m.safety}</p><p className="tag">{m.review_status}</p></article>)}</div>}
      </section>

      <section className="section future">
        <div className="eyebrow">03 / BUILD</div><h2>Knowledge Stories & Research Lab</h2>
        <p>Next: consent-based story submissions, verified source links, multilingual support, and AI reliability tests for retrieval and citation quality.</p>
        <div className="pillrow"><span>Community knowledge</span><span>Scientific sources</span><span>AI reliability</span><span>Evidence transparency</span></div>
      </section>
    </main>
    <footer><b>NANI AI</b> · Preserving the wisdom of generations. Building the innovation of the next.<br/><small>Sample records are demonstrations only and have not been medically reviewed.</small></footer>
  </div>;
}
