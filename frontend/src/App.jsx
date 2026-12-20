import { useEffect, useState } from "react";

const agents = [
  {
    key: "defender",
    name: "Defender Agent",
    role: "Generates Sigma detection rules",
    status: "waiting",
    description:
      "Reads the threat report and creates a provider-aware detection rule.",
  },
  {
    key: "attacker",
    name: "Attacker Agent",
    role: "Creates goal-preserving attack variants",
    status: "waiting",
    description:
      "Proposes new procedures that preserve the original attacker objective.",
  },
  {
    key: "evaluator",
    name: "Evaluator",
    role: "Measures rule effectiveness",
    status: "waiting",
    description:
      "Tests original, variant, held-out, and benign CloudTrail events.",
  },
];

const techniqueOptions = [
  {
    id: "aws.discovery.ec2-download-user-data",
    label: "AWS EC2 user-data retrieval",
  },
  {
    id: "aws.persistence.iam-backdoor-user",
    label: "AWS IAM backdoor user",
  },
];

function displayStatus(status) {
  if (!status) {
    return "Waiting";
  }

  return status.charAt(0).toUpperCase() + status.slice(1);
}

function App() {
  const [report, setReport] = useState("");
  const [fileName, setFileName] = useState("");
  const [technique, setTechnique] = useState(
    "aws.discovery.ec2-download-user-data"
  );
  const [started, setStarted] = useState(false);
  const [experiment, setExperiment] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const experimentId = experiment?.experiment_id;

    if (!experimentId) {
      return undefined;
    }

    let active = true;

    async function pollExperiment() {
      try {
        const response = await fetch(
          `http://localhost:8000/api/experiments/${experimentId}`
        );

        if (!response.ok) {
          throw new Error("Could not read experiment status.");
        }

        const data = await response.json();

        if (active && !data.error) {
          setExperiment(data);

          if (data.status === "failed") {
            setError(data.error || "The experiment failed.");
          }
        }
      } catch (pollError) {
        if (active) {
          setError(
            pollError.message ||
              "Could not connect to the experiment status endpoint."
          );
        }
      }
    }

    pollExperiment();

    const intervalId = setInterval(pollExperiment, 2000);

    return () => {
      active = false;
      clearInterval(intervalId);
    };
  }, [experiment?.experiment_id]);

  function handleFileChange(event) {
    const file = event.target.files?.[0];

    if (!file) {
      return;
    }

    setFileName(file.name);

    const reader = new FileReader();

    reader.onload = (loadEvent) => {
      setReport(String(loadEvent.target?.result || ""));
    };

    reader.readAsText(file);
  }

  async function startExperiment() {
    if (!report.trim()) {
      return;
    }

    setError("");
    setExperiment(null);
    setStarted(true);

    try {
      const response = await fetch("http://localhost:8000/api/experiments", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          report,
          technique,
        }),
      });

      if (!response.ok) {
        throw new Error("The backend rejected the experiment.");
      }

      const data = await response.json();
      setExperiment(data);
    } catch (requestError) {
      setStarted(false);
      setError(
        requestError.message ||
          "Could not connect to the local backend. Is port 8000 running?"
      );
    }
  }

  const experimentStatus = experiment?.status;

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">CLOUD DETECTION RESEARCH PLATFORM</p>
          <h1>StressLab</h1>
        </div>

        <div className="topbar-status">
          <span className="status-dot" />
          Local workspace
        </div>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <p className="eyebrow">MULTI-AGENT EXPERIMENTS</p>

          <h2>Stress-test detection rules against attack variants.</h2>

          <p className="hero-description">
            Upload a threat report and coordinate a defender agent, an attacker
            agent, and a deterministic evaluator in one reproducible workflow.
          </p>
        </div>

        <div className="hero-stat">
          <span>Current model</span>
          <strong>Gemini 3.5 Flash-Lite</strong>
          <small>Configured locally</small>
        </div>
      </section>

      <section className="workspace-grid">
        <div className="panel experiment-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">01 / INPUT</p>
              <h3>New experiment</h3>
            </div>

            <span className="badge">
              {experimentStatus ? displayStatus(experimentStatus) : "Draft"}
            </span>
          </div>

          <label htmlFor="technique">Cloud technique</label>

          <select
            id="technique"
            value={technique}
            onChange={(event) => setTechnique(event.target.value)}
            disabled={started && experimentStatus !== "failed"}
          >
            {techniqueOptions.map((option) => (
              <option value={option.id} key={option.id}>
                {option.label}
              </option>
            ))}
          </select>

          <label htmlFor="report">Threat report</label>

          <textarea
            id="report"
            value={report}
            onChange={(event) => setReport(event.target.value)}
            placeholder="Paste a threat report here, or upload a text/Markdown file..."
          />

          <div className="input-actions">
            <label className="upload-button" htmlFor="report-file">
              Upload report
            </label>

            <input
              id="report-file"
              type="file"
              accept=".txt,.md,.markdown"
              onChange={handleFileChange}
            />

            {fileName && <span className="file-name">{fileName}</span>}
          </div>

          <button
            className="primary-button"
            onClick={startExperiment}
            disabled={!report.trim() || started}
          >
            {experimentStatus === "defender_completed"
              ? "Defender completed"
              : experimentStatus === "failed"
                ? "Experiment failed"
                : started
                  ? "Experiment running"
                  : "Start experiment"}
          </button>

          {error && <p className="error-message">{error}</p>}
        </div>

        <div className="panel workflow-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">02 / WORKFLOW</p>
              <h3>Agent pipeline</h3>
            </div>

            <span className="run-id">
              {experiment?.experiment_id || "Not started"}
            </span>
          </div>

          <div className="agent-list">
            {agents.map((agent, index) => {
              const currentStatus =
                experiment?.agents?.[agent.key] || agent.status;

              return (
                <article className="agent-card" key={agent.key}>
                  <div className="agent-number">0{index + 1}</div>

                  <div className="agent-content">
                    <div className="agent-title-row">
                      <h4>{agent.name}</h4>

                      <span className={`agent-status ${currentStatus}`}>
                        {displayStatus(currentStatus)}
                      </span>
                    </div>

                    <p className="agent-role">{agent.role}</p>

                    <p className="agent-description">
                      {agent.description}
                    </p>
                  </div>
                </article>
              );
            })}
          </div>
        </div>

        {experiment?.artifacts?.generated_rule && (
          <div className="artifact-panel">
            <p className="eyebrow">03 / DEFENDER OUTPUT</p>
            <h3>Generated Sigma rule</h3>

            <p className="artifact-path">
              {experiment.artifacts.generated_rule}
            </p>

            {experiment.defender?.validation_output && (
              <pre className="validation-output">
                {experiment.defender.validation_output}
              </pre>
            )}
          </div>
        )}
      </section>

      <section className="bottom-grid">
        <div className="metric-card">
          <span>Rules generated</span>
          <strong>
            {experiment?.artifacts?.generated_rule ? "1" : "—"}
          </strong>
          <small>
            {experiment?.artifacts?.generated_rule
              ? "Defender output available"
              : "Awaiting Defender Agent"}
          </small>
        </div>

        <div className="metric-card">
          <span>Held-out detection</span>
          <strong>—</strong>
          <small>Will be calculated by Evaluator</small>
        </div>

        <div className="metric-card">
          <span>False-alarm rate</span>
          <strong>—</strong>
          <small>Will be calculated by Evaluator</small>
        </div>
      </section>
    </main>
  );
}

export default App;