import { useEffect, useState } from "react";

const API = "http://127.0.0.1:8000/api";

type Source = {
  id: number;
  title: string;
  url: string;
  doi: string;
  publication_year: number | null;
  verified: boolean;
};

type Practice = {
  practice_id: number;
  practice_name: string;
  region_community: string;
  language: string;
  cultural_background: string;
  traditional_claim: string;
  ingredients: string;
  intended_traditional_use: string;
  evidence_summary: string;
  evidence_limitations: string;
  safety_concerns: string;
  evidence_classification: string;
  evidence_rationale: string;
  review_status: string;
  demo_record: boolean;
  sources: Source[];
};

type StoryForm = {
  title: string;
  story_text: string;
  region_community: string;
  language: string;
  contributor_name: string;
  consent_to_publish: boolean;
  consent_to_research_use: boolean;
};

export default function App() {
  const [tab, setTab] = useState("archive");
  const [items, setItems] = useState<Practice[]>([]);
  const [query, setQuery] = useState("");
  const [detail, setDetail] = useState<Practice | null>(null);

  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<any>(null);

  const [story, setStory] = useState<StoryForm>({
    title: "",
    story_text: "",
    region_community: "",
    language: "",
    contributor_name: "anonymous",
    consent_to_publish: false,
    consent_to_research_use: false,
  });

  const [impact, setImpact] = useState<any>(null);
  const [status, setStatus] = useState("");

  async function loadPractices() {
    try {
      const response = await fetch(
        `${API}/practices?q=${encodeURIComponent(query)}`
      );

      const data = await response.json();

      setItems(data.items || []);
      setStatus("API connected");
    } catch {
      setStatus(
        "Backend not reachable. Start FastAPI at port 8000."
      );
    }
  }

  useEffect(() => {
    loadPractices();

    fetch(`${API}/impact/summary`)
      .then((response) => response.json())
      .then(setImpact)
      .catch(() => {});
  }, []);

  async function exploreEvidence() {
    try {
      const response = await fetch(`${API}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question,
        }),
      });

      setAnswer(await response.json());
    } catch {
      setStatus("Evidence Explorer request failed.");
    }
  }

  async function submitStory(event: React.FormEvent) {
    event.preventDefault();

    try {
      const response = await fetch(`${API}/stories`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(story),
      });

      setStatus(
        response.ok
          ? "Story received for moderation; it is not public automatically."
          : "Story submission failed."
      );
    } catch {
      setStatus("Backend not reachable.");
    }
  }

  async function runReliabilityTest() {
    try {
      const response = await fetch(`${API}/evaluations/run`, {
        method: "POST",
      });

      setAnswer(await response.json());
    } catch {
      setStatus("Evaluation endpoint failed.");
    }
  }

  return (
    <main>
      <header>
        <div className="brand">
          NANI AI <span>0.2.0</span>
        </div>

        <small>CULTURE · KNOWLEDGE · EVIDENCE</small>

        <h1>
          Every generation has knowledge.
          <br />
          <em>Every claim deserves evidence.</em>
        </h1>

        <p>
          A digital archive connecting cultural health traditions
          with research, context, and responsible evidence exploration.
        </p>

        <div className="notice">
          Educational prototype only. Not medical advice,
          diagnosis, or treatment guidance.
        </div>
      </header>

      <nav>
        {[
          ["archive", "Culture Archive"],
          ["explorer", "Evidence Explorer"],
          ["stories", "Knowledge Stories"],
          ["impact", "Research & Impact"],
          ["lab", "AI Reliability Lab"],
        ].map(([id, label]) => (
          <button
            key={id}
            className={tab === id ? "active" : ""}
            onClick={() => setTab(id)}
          >
            {label}
          </button>
        ))}
      </nav>

      {tab === "archive" && (
        <section>
          <h2>Culture Archive</h2>

          <div className="search">
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search practices, ingredients, region…"
            />

            <button onClick={loadPractices}>Search</button>
          </div>

          <p>
            {items.length} records · {status}
          </p>

          <div className="cards">
            {items.map((practice) => (
              <article key={practice.practice_id}>
                <label>
                  {practice.review_status.toUpperCase()}
                  {practice.demo_record ? " · DEMO" : ""}
                </label>

                <h3>{practice.practice_name}</h3>

                <p>
                  {practice.region_community} · {practice.language}
                </p>

                <button
                  className="link"
                  onClick={() => setDetail(practice)}
                >
                  Explore record ↗
                </button>
              </article>
            ))}
          </div>

          {detail && (
            <article className="detail">
              <button onClick={() => setDetail(null)}>
                ← Back to archive
              </button>

              <h2>{detail.practice_name}</h2>

              <h3>Cultural background</h3>
              <p>{detail.cultural_background}</p>

              <h3>Traditional claim (not proof)</h3>
              <p>{detail.traditional_claim}</p>

              <h3>Components</h3>
              <p>{detail.ingredients}</p>

              <h3>Traditional use</h3>
              <p>{detail.intended_traditional_use}</p>

              <h3>Scientific evidence summary</h3>
              <p>{detail.evidence_summary}</p>

              <h3>Limitations</h3>
              <p>{detail.evidence_limitations}</p>

              <h3>Safety information</h3>
              <p>{detail.safety_concerns}</p>

              <h3>Evidence classification</h3>
              <p>
                {detail.evidence_classification}:{" "}
                {detail.evidence_rationale}
              </p>

              <h3>Sources</h3>

              {detail.sources?.length ? (
                detail.sources.map((source) => (
                  <p key={source.id}>
                    {source.title} (
                    {source.publication_year || "year n/a"})
                    {source.verified
                      ? " · verified"
                      : " · not verified"}

                    {source.url && (
                      <>
                        {" "}
                        <a
                          href={source.url}
                          target="_blank"
                          rel="noreferrer"
                        >
                          Open source
                        </a>
                      </>
                    )}

                    {" "}
                    {source.doi}
                  </p>
                ))
              ) : (
                <p>No sources attached.</p>
              )}
            </article>
          )}
        </section>
      )}

      {tab === "explorer" && (
        <section>
          <h2>Evidence Explorer</h2>

          <p>
            Searches archive records only. AI generation is optional
            and uses retrieved records. No diagnosis or treatment advice.
          </p>

          <div className="search">
            <input
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask about cultural context or available evidence…"
            />

            <button onClick={exploreEvidence}>
              Explore
            </button>
          </div>

          {answer && (
            <article>
              <label>{answer.mode}</label>

              <p>{answer.answer}</p>

              <h3>Retrieved records</h3>

              {answer.retrieved?.map((practice: any) => (
                <p key={practice.practice_id}>
                  <b>{practice.practice_name}</b>
                  {" · "}
                  {practice.review_status}

                  {practice.sources?.map((source: any) => (
                    <span key={source.id}>
                      {" · "}
                      {source.title} (source {source.id})
                    </span>
                  ))}
                </p>
              ))}

              <p className="notice">{answer.disclaimer}</p>
            </article>
          )}
        </section>
      )}

      {tab === "stories" && (
        <section>
          <h2>Knowledge Stories</h2>

          <p>
            Share cultural history only with appropriate permission.
            Submissions are private and pending moderation by default.
          </p>

          <form onSubmit={submitStory}>
            <input
              placeholder="Story title"
              value={story.title}
              onChange={(event) =>
                setStory({ ...story, title: event.target.value })
              }
            />

            <textarea
              required
              minLength={20}
              placeholder="Cultural story/context (avoid sensitive personal health details)"
              value={story.story_text}
              onChange={(event) =>
                setStory({
                  ...story,
                  story_text: event.target.value,
                })
              }
            />

            <input
              placeholder="Region/community (optional)"
              value={story.region_community}
              onChange={(event) =>
                setStory({
                  ...story,
                  region_community: event.target.value,
                })
              }
            />

            <input
              placeholder="Language (optional)"
              value={story.language}
              onChange={(event) =>
                setStory({
                  ...story,
                  language: event.target.value,
                })
              }
            />

            <label>
              <input
                type="checkbox"
                checked={story.consent_to_publish}
                onChange={(event) =>
                  setStory({
                    ...story,
                    consent_to_publish: event.target.checked,
                  })
                }
              />

              I consent to publication after moderation.
            </label>

            <label>
              <input
                type="checkbox"
                checked={story.consent_to_research_use}
                onChange={(event) =>
                  setStory({
                    ...story,
                    consent_to_research_use: event.target.checked,
                  })
                }
              />

              I consent to anonymized research use.
            </label>

            <button type="submit">Submit story</button>
          </form>

          <p>{status}</p>
        </section>
      )}

      {tab === "impact" && (
        <section>
          <h2>Research & Community Impact</h2>

          <p>
            These are live database counts, not claims of proven
            social impact. Distinguish actual survey results
            from placeholders.
          </p>

          <div className="cards">
            {impact &&
              Object.entries(impact).map(([key, value]) => (
                <article key={key}>
                  <label>DATABASE INDICATOR</label>
                  <h3>{String(value)}</h3>
                  <p>{key.replaceAll("_", " ")}</p>
                </article>
              ))}
          </div>

          <h3>Economics teammate's deliverables</h3>

          <ul>
            <li>Survey questions and anonymized results</li>
            <li>Participant count, audience types, and methodology</li>
            <li>Needs, trust, and health-literacy findings</li>
            <li>Potential users and institutional partners</li>
            <li>Operating-cost estimate and sustainability options</li>
            <li>Impact indicators with baseline and measurement plan</li>
          </ul>

          <p>
            Import actual survey results through
            POST /api/impact/survey-results in Swagger.
            Do not fabricate responses or display demo results as real.
          </p>
        </section>
      )}

      {tab === "lab" && (
        <section>
          <h2>AI Reliability Lab</h2>

          <p>
            Starter smoke tests only. They are not a validated
            medical or AI safety benchmark.
          </p>

          <button onClick={runReliabilityTest}>
            Run retrieval smoke test
          </button>

          {answer && (
            <pre>{JSON.stringify(answer, null, 2)}</pre>
          )}

          <h3>Evaluation criteria to implement with medical review</h3>

          <ul>
            <li>Retrieval relevance / Precision@5</li>
            <li>Source citation correctness</li>
            <li>Unsupported claim rate</li>
            <li>Appropriate abstention when evidence is insufficient</li>
            <li>Safety boundary compliance</li>
            <li>Latency and per-query cost</li>
          </ul>
        </section>
      )}

      <footer>
        <b>NANI AI</b> · Preserving the wisdom of generations.
        Building the innovation of the next.

        <p>
          Demo records are placeholders and have not been medically reviewed.
        </p>
      </footer>
    </main>
  );
}