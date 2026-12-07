import { useEffect, useState } from "react";
import axios from "axios";
import {
  Search, Users, Mail, Target, RefreshCw,
  ExternalLink, Copy, Sparkles, Save,
  Briefcase, Clock
} from "lucide-react";
import "./App.css";

const API = "https://founderreach-ai-jary.onrender.com";

const STATUSES = [
  "draft",
  "ready",
  "contacted",
  "replied",
  "follow_up",
  "closed"
];

export default function App() {
  const [tab, setTab] = useState("discover");
  const [startups, setStartups] = useState([]);
  const [founders, setFounders] = useState([]);
  const [profileId, setProfileId] = useState(
    localStorage.getItem("profileId") || ""
  );
  const [matches, setMatches] = useState([]);
  const [email, setEmail] = useState(null);
  const [outreach, setOutreach] = useState([]);
  const [loading, setLoading] = useState(false);
  const [search, setSearch] = useState("");
  const [founderProfile, setFounderProfile] = useState(null);

  // Recipient email for opening the generated email
  const [recipientEmail, setRecipientEmail] = useState("");

  const [profile, setProfile] = useState({
    full_name: "Asmita Ajetrao",
    email: "ajetraoriya@gmail.com",
    education: "Computer Engineering",
    skills: ["Python", "Machine Learning", "React", "FastAPI"],
    interests: ["Artificial Intelligence", "Startups"],
    experience: "Machine Learning and Software Development Intern",
    projects: ["AI Defect Detection", "Anxiety Prediction"],
    career_goals: "Work with an early-stage AI startup"
  });

  useEffect(() => {
    loadDiscoverData();
  }, []);

  const loadDiscoverData = async () => {
    try {
      const [startupRes, founderRes] = await Promise.all([
        axios.get(`${API}/api/startups/`),
        axios.get(`${API}/api/founders/`)
      ]);

      setStartups(startupRes.data);
      setFounders(founderRes.data);
    } catch (e) {
      console.error(e);
    }
  };

  const loadOutreach = async () => {
    if (!profileId) {
      alert("Create your profile first.");
      return;
    }

    try {
      const { data } = await axios.get(
        `${API}/api/emails/outreach/${profileId}`
      );

      setOutreach(data.records || []);
    } catch (e) {
      alert(
        e.response?.data?.detail ||
        "Unable to load outreach records."
      );
    }
  };

  const createProfile = async () => {
    setLoading(true);

    try {
      const { data } = await axios.post(
        `${API}/api/profile/`, profile
      );

      setProfileId(data.user_id);
      localStorage.setItem("profileId", data.user_id);
      alert("Profile created successfully!");

    } catch (e) {
      alert(JSON.stringify(e.response?.data || e.message));
    } finally {
      setLoading(false);
    }
  };

  const findMatches = async () => {
    if (!profileId) {
      return alert("Create your profile first.");
    }

    setLoading(true);

    try {
      const { data } = await axios.post(
        `${API}/api/matches/${profileId}`
      );

      setMatches(data.matches || []);
      setTab("matches");

    } catch (e) {
      alert(JSON.stringify(e.response?.data || e.message));
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    setLoading(true);

    try {
      if (tab === "discover") {
        await loadDiscoverData();

      } else if (tab === "matches") {
        if (!profileId) {
          alert("Create your profile first.");
          return;
        }

        const { data } = await axios.post(
          `${API}/api/matches/${profileId}`
        );

        setMatches(data.matches || []);

      } else if (tab === "profile") {
        alert("Your current profile information is preserved.");

      } else if (tab === "email") {
        if (!email) {
          alert("No email is currently selected.");
          return;
        }

        if (!email.draft_id) {
          alert("This email is not saved yet. Save Draft first.");
          return;
        }

        const { data } = await axios.get(
          `${API}/api/emails/drafts/${email.draft_id}`,
          {
            params: { user_id: profileId }
          }
        );

        setEmail(prev => ({
          ...prev,
          subject: data.subject,
          email_body: data.body,
          draft_id: data.draft_id,
          founder_id: data.founder_id,
          user_id: data.user_id
        }));

        alert("Saved email draft reloaded successfully!");

      } else if (tab === "outreach") {
        await loadOutreach();
      }

    } catch (e) {
      alert(
        e.response?.data?.detail ||
        "Unable to refresh data. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const viewFounderProfile = async (founderId) => {
    setLoading(true);

    try {
      const { data } = await axios.get(
        `${API}/api/founders/${founderId}`
      );

      setFounderProfile(data);

    } catch (e) {
      alert(
        e.response?.data?.detail ||
        "Unable to load founder profile."
      );
    } finally {
      setLoading(false);
    }
  };

  const generateEmail = async (founder) => {
    setLoading(true);

    try {
      const { data } = await axios.post(
        `${API}/api/emails/generate`,
        {
          user_name: profile.full_name,
          skills: profile.skills,
          projects: profile.projects,
          career_goals: profile.career_goals,
          founder_name: founder.founder_name || founder.full_name,
          startup_name: founder.startup_name,
          industry: founder.industry,
          description: founder.description || ""
        }
      );

      setEmail({
        ...data,
        founder_id: founder.founder_id,
        user_id: profileId,
        draft_id: null
      });

      setRecipientEmail("");
      setTab("email");

    } catch (e) {
      alert(JSON.stringify(e.response?.data || e.message));
    } finally {
      setLoading(false);
    }
  };

  const saveEmailDraft = async () => {
    if (!email || !profileId || !email.founder_id) {
      return alert("Missing profile or founder information.");
    }

    setLoading(true);

    try {
      const payload = {
        user_id: profileId,
        founder_id: email.founder_id,
        subject: email.subject,
        body: email.email_body
      };

      let response;

      if (email.draft_id) {
        response = await axios.put(
          `${API}/api/emails/drafts/${email.draft_id}`,
          payload
        );
      } else {
        response = await axios.post(
          `${API}/api/emails/drafts`,
          payload
        );
      }

      setEmail(prev => ({
        ...prev,
        draft_id: response.data.draft_id
      }));

      alert(response.data.message);

    } catch (e) {
      alert(JSON.stringify(e.response?.data || e.message));
    } finally {
      setLoading(false);
    }
  };

  const updateOutreachStatus = async (draftId, status) => {
    if (!profileId) return;

    setLoading(true);

    try {
      const { data } = await axios.patch(
        `${API}/api/emails/drafts/${draftId}/status`,
        {
          user_id: profileId,
          status,
          notes: `Status changed to ${status.replace("_", " ")}`
        }
      );

      await loadOutreach();

      alert(data.message);

    } catch (e) {
      alert(
        e.response?.data?.detail ||
        "Unable to update outreach status."
      );
    } finally {
      setLoading(false);
    }
  };

  const openOutreach = async () => {
    setTab("outreach");
    setLoading(true);

    try {
      if (!profileId) {
        alert("Create your profile first.");
        return;
      }

      const { data } = await axios.get(
        `${API}/api/emails/outreach/${profileId}`
      );

      setOutreach(data.records || []);

    } catch (e) {
      alert(
        e.response?.data?.detail ||
        "Unable to load outreach records."
      );
    } finally {
      setLoading(false);
    }
  };

  const copyEmail = async () => {
    try {
      await navigator.clipboard.writeText(
        `Subject: ${email.subject}\n\n${email.email_body}`
      );

      alert("Email copied successfully!");

    } catch {
      alert("Unable to copy email.");
    }
  };

  // Open the user's configured email application
  const openEmailApp = () => {
  if (!email) {
    alert("Generate an email first.");
    return;
  }

  const recipient = recipientEmail.trim();

  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(recipient)) {
    alert("Please enter a valid recipient email address.");
    return;
  }

  const gmailUrl =
    `https://mail.google.com/mail/?view=cm&fs=1` +
    `&to=${encodeURIComponent(recipient)}` +
    `&su=${encodeURIComponent(email.subject)}` +
    `&body=${encodeURIComponent(email.email_body)}`;

  window.open(gmailUrl, "_blank");
};

  const visibleStartups = startups.filter(s =>
    `${s.name} ${s.industry} ${s.description}`
      .toLowerCase().includes(search.toLowerCase())
  );

  const statusLabel = status =>
    status.replace("_", " ").replace(/\b\w/g, c => c.toUpperCase());

  return (
    <div className="app">

      <aside className="sidebar">
        <h2><Sparkles /> FounderReach</h2>
        <p>AI Startup Discovery</p>

        {[
          ["discover", Search, "Discover"],
          ["profile", Users, "My Profile"],
          ["matches", Target, "AI Matches"],
          ["email", Mail, "Email Studio"],
          ["outreach", Briefcase, "Outreach"]
        ].map(([id, Icon, label]) => (
          <button
            className={tab === id ? "active" : ""}
            key={id}
            onClick={() =>
              id === "outreach" ? openOutreach() : setTab(id)
            }
          >
            <Icon size={18}/> {label}
          </button>
        ))}

        <div className="sidebar-bottom">
          Powered by AI Matching
        </div>
      </aside>

      <main className="main">

        <header>
          <div>
            <span className="eyebrow">
              STARTUP CAREER PLATFORM
            </span>

            <h1>
              {tab === "discover" ? "Discover Startups" :
               tab === "profile" ? "Your Profile" :
               tab === "matches" ? "Your AI Matches" :
               tab === "outreach" ? "Outreach Tracking" :
               "Email Studio"}
            </h1>

            <p>
              Find opportunities. Connect with founders. Build your future.
            </p>
          </div>

          <button
            className="refresh"
            onClick={handleRefresh}
            disabled={loading}
          >
            <RefreshCw size={17}/> Refresh
          </button>
        </header>

        {loading && <p>Processing your request...</p>}

        {/* DISCOVER STARTUPS */}

        {tab === "discover" && <>
          <div className="stats">
            <Stat icon={Search} label="Startups" value={startups.length}/>
            <Stat icon={Users} label="Founders" value={founders.length}/>
            <Stat icon={Target} label="Matches" value={matches.length}/>
          </div>

          <div className="search-box">
            <Search/>
            <input
              placeholder="Search startups, industries..."
              value={search}
              onChange={e => setSearch(e.target.value)}
            />
          </div>

          <h2>Explore startups</h2>

          <div className="cards">
            {visibleStartups.map(s => (
              <article className="startup-card" key={s.id}>
                <span className="tag">{s.industry}</span>
                <h3>{s.name}</h3>

                <p>
                  {s.description ||
                   "Explore this startup and its opportunities."}
                </p>

                <small>
                  {s.location} · {s.stage || "Early stage"}
                </small>

                <button onClick={findMatches}>
                  Find opportunities <ExternalLink size={15}/>
                </button>
              </article>
            ))}
          </div>
        </>}

        {/* USER PROFILE */}

        {tab === "profile" && <>
          <section className="panel">
            <h2>Professional profile</h2>

            <label>Full name</label>
            <input
              value={profile.full_name}
              onChange={e => setProfile({
                ...profile, full_name: e.target.value
              })}
            />

            <label>Email</label>
            <input
              value={profile.email}
              onChange={e => setProfile({
                ...profile, email: e.target.value
              })}
            />

            <label>Education</label>
            <input
              value={profile.education}
              onChange={e => setProfile({
                ...profile, education: e.target.value
              })}
            />

            <label>Career goals</label>
            <textarea
              value={profile.career_goals}
              onChange={e => setProfile({
                ...profile, career_goals: e.target.value
              })}
            />

            <p>
              <b>Skills:</b> {profile.skills.join(", ")}
            </p>

            <button
              className="primary"
              onClick={createProfile}
              disabled={loading}
            >
              Save Profile
            </button>

            <button
              className="primary secondary"
              onClick={findMatches}
              disabled={loading}
            >
              Find My Matches
            </button>
          </section>
        </>}

        {/* AI MATCHES */}

        {tab === "matches" && <>
          <div className="section-heading">
            <h2>Recommended founders</h2>

            <button
              className="primary"
              onClick={findMatches}
              disabled={loading}
            >
              Find Matches
            </button>
          </div>

          <div className="cards">
            {matches.map((m, i) => (
              <article
                className="startup-card"
                key={m.founder_id || i}
              >
                <span className="tag">AI Recommended</span>

                <h3>{m.founder_name}</h3>
                <p>{m.startup_name} · {m.industry}</p>
                <p>{m.description}</p>

                <h2>
                  {Math.min(m.match_score * 10, 100).toFixed(1)}/100
                </h2>

                <small>Match Index</small>

                <button
                  className="primary secondary"
                  onClick={() => viewFounderProfile(m.founder_id)}
                  disabled={loading}
                >
                  <Users size={16}/> View Profile
                </button>

                <button
                  onClick={() => generateEmail(m)}
                  disabled={loading}
                >
                  <Mail size={16}/> Generate Email
                </button>
              </article>
            ))}
          </div>
        </>}

        {/* EMAIL STUDIO */}

        {tab === "email" && <>
          <section className="panel">
            <h2><Mail/> Personalized Outreach</h2>

            {email ? <>
              <label>Subject</label>
              <input
                value={email.subject}
                onChange={e => setEmail({
                  ...email,
                  subject: e.target.value
                })}
              />

              <label>Email body</label>
              <textarea
                rows={12}
                value={email.email_body}
                onChange={e => setEmail({
                  ...email,
                  email_body: e.target.value
                })}
              />

              {/* Recipient email field */}
              <label>Recipient Email Address</label>
              <input
                type="email"
                placeholder="Enter recipient email address"
                value={recipientEmail}
                onChange={e => setRecipientEmail(e.target.value)}
              />

              <div className="email-actions">
                <button
                  className="primary"
                  onClick={saveEmailDraft}
                  disabled={loading}
                >
                  <Save size={16}/>
                  {email.draft_id ? "Update Draft" : "Save Draft"}
                </button>

                <button
                  className="primary secondary"
                  onClick={copyEmail}
                >
                  <Copy size={16}/> Copy Email
                </button>

                {/* Open email in configured email application */}
                <button
                  className="primary secondary"
                  onClick={openEmailApp}
                >
                  <ExternalLink size={16}/> Open in Gmail
                </button>
              </div>

              {email.draft_id && (
                <p className="success-message">
                  Draft saved successfully.
                </p>
              )}

            </> : (
              <p>Generate an email from your AI Matches page.</p>
            )}
          </section>
        </>}

        {/* OUTREACH TRACKING */}

        {tab === "outreach" && <>
          <div className="section-heading">
            <div>
              <h2>Your Outreach Records</h2>
              <p>Track your saved emails and founder communication.</p>
            </div>

            <button
              className="primary"
              onClick={loadOutreach}
              disabled={loading}
            >
              <RefreshCw size={16}/> Load Records
            </button>
          </div>

          <div className="stats">
            <Stat
              icon={Mail}
              label="Total Drafts"
              value={outreach.length}
            />
            <Stat
              icon={Briefcase}
              label="Contacted"
              value={outreach.filter(x =>
                ["contacted", "replied", "follow_up", "closed"]
                  .includes(x.status)
              ).length}
            />
            <Stat
              icon={Clock}
              label="Follow-ups"
              value={outreach.filter(x =>
                x.status === "follow_up"
              ).length}
            />
          </div>

          {outreach.length === 0 ? (
            <section className="panel">
              <h3>No outreach records yet</h3>
              <p>
                Generate an email from AI Matches and save it
                to start tracking your outreach.
              </p>
              <button
                className="primary"
                onClick={() => setTab("matches")}
              >
                Go to AI Matches
              </button>
            </section>
          ) : (
            <div className="cards">
              {outreach.map(record => (
                <article
                  className="startup-card"
                  key={record.draft_id}
                >
                  <span className="tag">
                    {record.industry || "Startup"}
                  </span>

                  <h3>{record.founder_name}</h3>

                  <p>
                    {record.startup_name}
                  </p>

                  <p>
                    <b>Subject:</b> {record.subject}
                  </p>

                  <p>
                    <b>Created:</b>{" "}
                    {record.created_at
                      ? new Date(record.created_at).toLocaleDateString()
                      : "Not available"}
                  </p>

                  <label>Outreach Status</label>

                  <select
                    value={record.status}
                    disabled={loading}
                    onChange={e =>
                      updateOutreachStatus(
                        record.draft_id,
                        e.target.value
                      )
                    }
                  >
                    {STATUSES.map(status => (
                      <option key={status} value={status}>
                        {statusLabel(status)}
                      </option>
                    ))}
                  </select>

                  <div className="outreach-history">
                    <h4>
                      <Clock size={16}/> Activity History
                    </h4>

                    {record.events?.length > 0 ? (
                      record.events.map((event, index) => (
                        <div key={index}>
                          <p>
                            <b>{statusLabel(event.event_type)}</b>
                          </p>
                          <small>{event.notes}</small>
                          <br/>
                          <small>
                            {event.event_date
                              ? new Date(event.event_date).toLocaleString()
                              : ""}
                          </small>
                        </div>
                      ))
                    ) : (
                      <p>No activity history available.</p>
                    )}
                  </div>
                </article>
              ))}
            </div>
          )}
        </>}

        {/* FOUNDER PROFILE MODAL */}

        {founderProfile && (
          <div
            className="profile-overlay"
            onClick={() => setFounderProfile(null)}
          >
            <section
              className="panel profile-modal"
              onClick={e => e.stopPropagation()}
            >
              <button
                className="refresh"
                onClick={() => setFounderProfile(null)}
              >
                Close ✕
              </button>

              <h2>{founderProfile.full_name}</h2>

              <p>
                {founderProfile.designation || "Founder"}
              </p>

              <h3>About Founder</h3>

              <p>
                {founderProfile.bio || "Biography not available."}
              </p>

              <h3>Startup Information</h3>

              {founderProfile.startup && <>
                <p>
                  <b>Name:</b> {founderProfile.startup.name}
                </p>

                <p>
                  <b>Industry:</b> {founderProfile.startup.industry || "Not specified"}
                </p>

                <p>
                  <b>Location:</b> {founderProfile.startup.location || "Not specified"}
                </p>

                <p>
                  {founderProfile.startup.description}
                </p>

                {founderProfile.startup.website && (
                  <p>
                    <a
                      href={founderProfile.startup.website}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      Startup Website
                    </a>
                  </p>
                )}
              </>}

              {founderProfile.linkedin_url && (
                <p>
                  <a
                    href={founderProfile.linkedin_url}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    View LinkedIn Profile
                  </a>
                </p>
              )}

              {founderProfile.source_url && (
                <p>
                  <a
                    href={founderProfile.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    View Source
                  </a>
                </p>
              )}

            </section>
          </div>
        )}

      </main>
    </div>
  );
}

function Stat({ icon: Icon, label, value }) {
  return (
    <div className="stat">
      <Icon size={22}/>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}