/* Sherlock Home — Zero-API, Offline, XSS-Safe Dossier Renderer */
(function () {
  "use strict";

  const TIER_META = {
    exact: { label: "Exact / Verified", short: "Exact", order: 0 },
    "cross-linked": { label: "Cross-Linked", short: "Cross-Linked", order: 1 },
    "visual-candidate": { label: "Possible Match", short: "Visual Match", order: 2 },
    unverified: { label: "Weak / Unverified", short: "Unverified", order: 3 },
    "ruled-out": { label: "Ruled Out", short: "Ruled Out", order: 4 },
  };

  const ROLE_LABELS = {
    "original-source": "Original Source",
    official: "Official Account",
    "cross-linked": "Cross-Linked Hub",
    reposter: "Reposter / Mirror",
    "fan-archive": "Fan / Archive",
    "stock-press": "Stock / Press",
    "possible-match": "Possible Match",
    "ruled-out": "Ruled Out",
  };

  const VERDICT_LABELS = {
    "exact-match-found": "Exact Public Match Found",
    "cross-linked-found": "Cross-Linked Public Profiles Found",
    "possible-leads-only": "Possible Leads Only (Unverified)",
    "no-match-found": "No Public Match Found",
    "scope-restricted": "Restricted by Privacy / Access Scope",
  };

  const STATUS_LABELS = {
    completed: "Completed",
    partial: "Partial",
    "needs-human-review": "Needs Human Review",
    "stopped-scope": "Stopped (Scope Gate)",
  };

  const PLATFORM_MONO = {
    instagram: "IG",
    x: "X",
    twitter: "X",
    threads: "TH",
    tiktok: "TT",
    youtube: "YT",
    linkedin: "IN",
    github: "GH",
    reddit: "RD",
    facebook: "FB",
    pinterest: "PI",
    behance: "BE",
    dribbble: "DR",
    medium: "MD",
    substack: "SS",
    twitch: "TW",
    soundcloud: "SC",
    linktree: "LT",
    website: "WB",
    wikipedia: "WK",
    imdb: "IM",
  };

  const state = {
    search: "",
    platform: "all",
    tier: "all",
    sort: "confidence-desc",
    ruledExpanded: true,
  };

  const DATA = loadCaseData();

  function loadCaseData() {
    const rawEl = document.getElementById("sherlock-data");
    if (!rawEl) {
      return { case: { title: "Missing dossier data" }, profiles: [], closest_matches: [], connections: [], search_log: [] };
    }
    try {
      const parsed = JSON.parse(rawEl.textContent || "{}");
      return {
        schema_version: parsed.schema_version || "1.0.0",
        case: parsed.case || {},
        profiles: Array.isArray(parsed.profiles) ? parsed.profiles : [],
        closest_matches: Array.isArray(parsed.closest_matches) ? parsed.closest_matches : [],
        connections: Array.isArray(parsed.connections) ? parsed.connections : [],
        search_log: Array.isArray(parsed.search_log) ? parsed.search_log : [],
      };
    } catch (_err) {
      return {
        case: { title: "Invalid dossier JSON", summary: "The embedded JSON payload could not be parsed." },
        profiles: [],
        closest_matches: [],
        connections: [],
        search_log: [],
      };
    }
  }

  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach((key) => {
        const val = attrs[key];
        if (val === undefined || val === null || val === false) return;
        if (key === "className") {
          node.className = String(val);
        } else if (key === "textContent") {
          node.textContent = String(val);
        } else if (key.startsWith("on") && typeof val === "function") {
          node.addEventListener(key.slice(2).toLowerCase(), val);
        } else {
          node.setAttribute(key, String(val));
        }
      });
    }
    if (children !== undefined && children !== null) {
      const list = Array.isArray(children) ? children : [children];
      list.forEach((child) => {
        if (child === undefined || child === null || child === false) return;
        if (child instanceof Node) {
          node.appendChild(child);
        } else {
          node.appendChild(document.createTextNode(String(child)));
        }
      });
    }
    return node;
  }

  function svgEl(tag, attrs, children) {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    if (attrs) {
      Object.keys(attrs).forEach((key) => {
        const val = attrs[key];
        if (val === undefined || val === null) return;
        node.setAttribute(key, String(val));
      });
    }
    if (children) {
      (Array.isArray(children) ? children : [children]).forEach((child) => {
        if (child instanceof Node) node.appendChild(child);
        else if (child !== null && child !== undefined) node.appendChild(document.createTextNode(String(child)));
      });
    }
    return node;
  }

  function safeWebUrl(url) {
    if (typeof url !== "string") return null;
    const trimmed = url.trim();
    if (!trimmed) return null;
    try {
      const parsed = new URL(trimmed);
      if (parsed.protocol === "https:" || parsed.protocol === "http:") {
        return parsed.href;
      }
      return null;
    } catch (_err) {
      return null;
    }
  }

  function safeImageDataUrl(src) {
    if (typeof src !== "string") return null;
    const trimmed = src.trim();
    if (!/^data:image\/(svg\+xml|png|jpeg|jpg|webp|gif)[;,]/i.test(trimmed)) {
      return null;
    }
    if (/<script|on\w+\s*=|javascript:/i.test(trimmed)) {
      return null;
    }
    return trimmed;
  }

  function safeTier(tier) {
    return Object.prototype.hasOwnProperty.call(TIER_META, tier) ? tier : "unverified";
  }

  function clampConfidence(val) {
    const n = Number(val);
    if (!Number.isFinite(n)) return 0;
    return Math.max(0, Math.min(100, Math.round(n)));
  }

  function formatNumber(n) {
    if (typeof n !== "number" || !Number.isFinite(n)) return null;
    return n.toLocaleString("en-US");
  }

  function platformMonogram(platform) {
    const key = String(platform || "").toLowerCase().trim();
    if (Object.prototype.hasOwnProperty.call(PLATFORM_MONO, key)) {
      return PLATFORM_MONO[key];
    }
    const letters = key.replace(/[^a-z0-9]/g, "");
    return (letters.slice(0, 2) || "WB").toUpperCase();
  }

  let toastTimer = null;
  function showToast(message) {
    const toast = document.getElementById("toast");
    if (!toast) return;
    toast.textContent = message;
    toast.hidden = false;
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      toast.hidden = true;
    }, 2200);
  }

  function copyText(text, label) {
    const value = String(text || "");
    if (!value) return;
    if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
      navigator.clipboard.writeText(value).then(
        () => showToast(`Copied ${label}`),
        () => fallbackCopy(value, label)
      );
    } else {
      fallbackCopy(value, label);
    }
  }

  function fallbackCopy(value, label) {
    try {
      const ta = el("textarea", { value: "", "aria-hidden": "true" });
      ta.value = value;
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      showToast(`Copied ${label}`);
    } catch (_err) {
      showToast("Copy unavailable in this browser");
    }
  }

  function triggerDownload(filename, content, mime) {
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = el("a", { href: url, download: filename });
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function buildMarkdownSummary() {
    const c = DATA.case || {};
    const lines = [
      `# ${c.title || "Sherlock Home Dossier"}`,
      "",
      `- **Case ID:** ${c.id || "—"}`,
      `- **Verdict:** ${VERDICT_LABELS[c.verdict] || c.verdict || "—"}`,
      `- **Status:** ${STATUS_LABELS[c.status] || c.status || "—"}`,
      `- **Date:** ${c.created_at || "—"}`,
      `- **Scope:** ${c.scope || "Public open-web sources only"}`,
      "",
      "## Executive Summary",
      c.summary || "—",
      "",
      "## Public Profiles & IDs",
      "",
      "| Platform | Handle / ID | Display Name | Tier | Confidence | Role | URL |",
      "| --- | --- | --- | --- | ---: | --- | --- |",
    ];
    DATA.profiles.forEach((p) => {
      const url = safeWebUrl(p.url) || "—";
      const tier = TIER_META[safeTier(p.tier)].short;
      const role = ROLE_LABELS[p.role] || p.role || "—";
      const handle = p.platform_user_id ? `${p.handle || "—"} (${p.platform_user_id})` : (p.handle || "—");
      lines.push(`| ${p.platform || "—"} | ${handle} | ${p.display_name || "—"} | ${tier} | ${clampConfidence(p.confidence)} | ${role} | ${url} |`);
    });
    if (DATA.closest_matches.length > 0) {
      lines.push("", "## Closest Matches");
      DATA.closest_matches.forEach((m) => {
        lines.push(`- **${m.title || "Match"}** (${m.platform || "—"}, ${clampConfidence(m.confidence)}/100, ${TIER_META[safeTier(m.tier)].short}): ${m.assessment || ""} ${safeWebUrl(m.url) || ""}`);
      });
    }
    if (Array.isArray(c.limitations) && c.limitations.length > 0) {
      lines.push("", "## Limitations");
      c.limitations.forEach((l) => lines.push(`- ${l}`));
    }
    if (Array.isArray(c.next_best_clues) && c.next_best_clues.length > 0) {
      lines.push("", "## Next Best Clues to Crack This Case");
      c.next_best_clues.forEach((q) => lines.push(`- ${q}`));
    }
    lines.push("", "_Public open-web sources only. Generated offline by Sherlock Home (zero APIs)._");
    return lines.join("\n");
  }

  function renderHeader() {
    const c = DATA.case || {};
    document.getElementById("case-title").textContent = c.title || "Untitled Investigation";
    document.getElementById("meta-case-id").textContent = `CASE: ${c.id || "UNSPECIFIED"}`;
    const verdictEl = document.getElementById("meta-verdict");
    verdictEl.textContent = VERDICT_LABELS[c.verdict] || c.verdict || "Pending";
    document.getElementById("meta-status").textContent = STATUS_LABELS[c.status] || c.status || "—";
    document.getElementById("meta-date").textContent = c.created_at ? String(c.created_at).slice(0, 10) : "—";
    document.getElementById("case-summary").textContent = c.summary || "No summary provided.";
    document.getElementById("case-scope").textContent = c.scope ? `Scope: ${c.scope}` : "";
  }

  function renderKPIs() {
    const grid = document.getElementById("kpi-grid");
    grid.textContent = "";
    const counts = { exact: 0, "cross-linked": 0, "visual-candidate": 0, unverified: 0, "ruled-out": 0 };
    DATA.profiles.forEach((p) => {
      counts[safeTier(p.tier)] += 1;
    });
    Object.keys(TIER_META).forEach((tier) => {
      const btn = el(
        "button",
        {
          type: "button",
          className: `kpi-card${state.tier === tier ? " active" : ""}`,
          "data-tier": tier,
          title: `Filter by ${TIER_META[tier].label}`,
          onclick: () => {
            state.tier = state.tier === tier ? "all" : tier;
            document.getElementById("filter-tier").value = state.tier;
            renderKPIs();
            renderFilteredViews();
          },
        },
        [
          el("span", { className: "kpi-count", textContent: String(counts[tier]) }),
          el("span", { className: "kpi-label", textContent: TIER_META[tier].short }),
        ]
      );
      grid.appendChild(btn);
    });
  }

  function renderSeedSection() {
    const c = DATA.case || {};
    const inputsEl = document.getElementById("seed-inputs");
    inputsEl.textContent = "";
    const inputs = Array.isArray(c.seed_inputs) ? c.seed_inputs : [];
    if (inputs.length === 0) {
      inputsEl.appendChild(el("p", { className: "panel-subtitle", textContent: "No seed inputs recorded." }));
    } else {
      inputs.forEach((item) => {
        const thumbSrc = safeImageDataUrl(item.thumbnail);
        const body = el("div", {}, [
          el("span", { className: "seed-type", textContent: item.type || "input" }),
          el("p", { className: "seed-label", textContent: item.label || "User-supplied clue" }),
          item.notes ? el("p", { className: "seed-notes", textContent: item.notes }) : null,
        ]);
        const row = el("div", { className: "seed-item" }, [
          thumbSrc ? el("img", { src: thumbSrc, alt: item.label || "Seed thumbnail", className: "seed-thumb" }) : null,
          body,
        ]);
        inputsEl.appendChild(row);
      });
    }

    const cluesEl = document.getElementById("extracted-clues");
    cluesEl.textContent = "";
    const clues = Array.isArray(c.extracted_clues) ? c.extracted_clues : [];
    if (clues.length === 0) {
      cluesEl.appendChild(el("p", { className: "panel-subtitle", textContent: "No extra contextual clues recorded." }));
    } else {
      clues.forEach((clue) => {
        cluesEl.appendChild(
          el("div", { className: "clue-chip" }, [
            el("span", { className: "clue-cat", textContent: clue.category || "clue" }),
            el("span", { textContent: clue.value || "—" }),
            clue.source ? el("span", { className: "clue-src", textContent: `Source: ${clue.source}` }) : null,
          ])
        );
      });
    }

    const limWrap = document.getElementById("limitations-wrap");
    const limList = document.getElementById("limitations-list");
    limList.textContent = "";
    const limitations = Array.isArray(c.limitations) ? c.limitations : [];
    if (limitations.length > 0) {
      limitations.forEach((item) => limList.appendChild(el("li", { textContent: item })));
      limWrap.hidden = false;
    } else {
      limWrap.hidden = true;
    }

    const nextWrap = document.getElementById("next-clues-wrap");
    const nextList = document.getElementById("next-clues-list");
    nextList.textContent = "";
    const nextClues = Array.isArray(c.next_best_clues) ? c.next_best_clues : [];
    if (nextClues.length > 0) {
      nextClues.forEach((item) => nextList.appendChild(el("li", { textContent: item })));
      nextWrap.hidden = false;
    } else {
      nextWrap.hidden = true;
    }
  }

  function populatePlatformFilter() {
    const sel = document.getElementById("filter-platform");
    const seen = new Set();
    DATA.profiles.forEach((p) => {
      if (p.platform) seen.add(String(p.platform));
    });
    DATA.closest_matches.forEach((m) => {
      if (m.platform) seen.add(String(m.platform));
    });
    Array.from(seen)
      .sort((a, b) => a.localeCompare(b))
      .forEach((plat) => {
        sel.appendChild(el("option", { value: plat, textContent: plat }));
      });
  }

  function matchesSearch(obj, query) {
    if (!query) return true;
    const hay = JSON.stringify(obj, (key, value) => (key === "thumbnail" ? undefined : value)).toLowerCase();
    return hay.includes(query);
  }

  function sortProfiles(list) {
    const copy = list.slice();
    copy.sort((a, b) => {
      if (state.sort === "confidence-asc") return clampConfidence(a.confidence) - clampConfidence(b.confidence);
      if (state.sort === "hop-asc") return (Number(a.hop) || 0) - (Number(b.hop) || 0) || clampConfidence(b.confidence) - clampConfidence(a.confidence);
      if (state.sort === "platform-asc") return String(a.platform || "").localeCompare(String(b.platform || ""));
      return clampConfidence(b.confidence) - clampConfidence(a.confidence);
    });
    return copy;
  }

  function buildProfileCard(p) {
    const tier = safeTier(p.tier);
    const conf = clampConfidence(p.confidence);
    const url = safeWebUrl(p.url);
    const roleLabel = ROLE_LABELS[p.role] || p.role || "Unclassified";
    const hopNum = Number.isInteger(p.hop) ? p.hop : null;

    const topLeft = el("div", { className: "platform-row" }, [
      el("div", { className: "platform-icon", textContent: platformMonogram(p.platform) }),
      el("div", {}, [
        el("h3", { className: "profile-name" }, [
          el("span", { textContent: p.display_name || p.handle || "Unnamed Profile" }),
          p.verified_badge ? el("span", { className: "verified-dot", title: "Publicly verified badge shown", textContent: "✓" }) : null,
        ]),
        el("div", { className: "platform-sub", textContent: p.platform || "Web" }),
      ]),
    ]);

    const idStripChildren = [
      el("span", { className: "handle-text", textContent: p.handle || "No handle shown" }),
      p.handle
        ? el("button", {
            type: "button",
            className: "btn-copy no-print",
            textContent: "Copy",
            onclick: () => copyText(p.handle, "handle"),
          })
        : null,
    ];
    if (p.platform_user_id) {
      idStripChildren.push(el("span", { className: "mini-chip mono", textContent: `ID: ${p.platform_user_id}` }));
      idStripChildren.push(
        el("button", {
          type: "button",
          className: "btn-copy no-print",
          textContent: "Copy ID",
          onclick: () => copyText(p.platform_user_id, "public ID"),
        })
      );
    }

    const chipRow = el("div", { className: "chip-row" }, [
      el("span", { className: "mini-chip", textContent: roleLabel }),
      hopNum !== null ? el("span", { className: "mini-chip mono", textContent: `Hop ${hopNum}` }) : null,
      p.image_match_type ? el("span", { className: "mini-chip", textContent: `Image: ${p.image_match_type}` }) : null,
      p.public_location ? el("span", { className: "mini-chip", textContent: `Listed: ${p.public_location}` }) : null,
    ]);

    const statsItems = [];
    const pc = p.public_counts || {};
    if (formatNumber(pc.followers) !== null) statsItems.push(["Followers", formatNumber(pc.followers)]);
    if (formatNumber(pc.following) !== null) statsItems.push(["Following", formatNumber(pc.following)]);
    if (formatNumber(pc.posts) !== null) statsItems.push(["Posts / Items", formatNumber(pc.posts)]);
    if (formatNumber(pc.subscribers) !== null) statsItems.push(["Subscribers", formatNumber(pc.subscribers)]);
    if (formatNumber(pc.repos) !== null) statsItems.push(["Public Repos", formatNumber(pc.repos)]);

    const statsRow =
      statsItems.length > 0
        ? el(
            "div",
            { className: "stats-row" },
            statsItems
              .map(([k, v]) => el("span", { className: "stat-item" }, [el("strong", { textContent: v }), ` ${k}`]))
              .concat(pc.as_of ? [el("span", { className: "stat-item", textContent: `(as of ${pc.as_of})` })] : [])
          )
        : null;

    const evidenceArr = Array.isArray(p.evidence) ? p.evidence : [];
    const caveatsArr = Array.isArray(p.caveats) ? p.caveats : [];
    const linksArr = Array.isArray(p.public_links) ? p.public_links : [];

    const validLinks = linksArr
      .map((lnk) => ({ label: lnk.label || lnk.url, url: safeWebUrl(lnk.url) }))
      .filter((lnk) => lnk.url);

    return el(
      "article",
      { id: `card-${p.id}`, className: "profile-card", "data-tier": tier },
      [
        el("div", { className: "card-top" }, [
          topLeft,
          el("span", { className: `tier-pill tier-${tier}`, textContent: TIER_META[tier].short }),
        ]),
        el("div", { className: "id-strip" }, idStripChildren),
        chipRow,
        el("div", { className: "conf-wrap" }, [
          el("div", { className: "conf-label-row" }, [
            el("span", { textContent: "Confidence Score" }),
            el("span", { className: "mono", textContent: `${conf} / 100` }),
          ]),
          el("div", { className: "conf-track" }, [
            el("div", { className: `conf-fill tier-${tier}`, style: `width: ${conf}%` }),
          ]),
        ]),
        p.bio_excerpt ? el("blockquote", { className: "bio-quote", textContent: p.bio_excerpt }) : null,
        statsRow,
        p.public_business_contact
          ? el("div", { className: "evidence-block" }, [
              el("h4", { textContent: "Published Public Business Contact" }),
              el("span", { className: "mono", textContent: p.public_business_contact }),
            ])
          : null,
        evidenceArr.length > 0
          ? el("div", { className: "evidence-block" }, [
              el("h4", { textContent: "Corroborating Public Evidence" }),
              el("ul", { className: "bullet-list evidence" }, evidenceArr.map((e) => el("li", { textContent: e }))),
            ])
          : null,
        caveatsArr.length > 0
          ? el("div", { className: "evidence-block" }, [
              el("h4", { textContent: "Caveats / Verification Notes" }),
              el("ul", { className: "bullet-list caveats" }, caveatsArr.map((c) => el("li", { textContent: c }))),
            ])
          : null,
        validLinks.length > 0
          ? el("div", { className: "evidence-block" }, [
              el("h4", { textContent: "Public Cross-Links" }),
              el(
                "div",
                { className: "card-links" },
                validLinks.map((lnk) =>
                  el("a", {
                    href: lnk.url,
                    target: "_blank",
                    rel: "noopener noreferrer",
                    className: "link-pill",
                    textContent: `${lnk.label} ↗`,
                  })
                )
              ),
            ])
          : null,
        el("div", { className: "card-footer" }, [
          el("span", { className: "discovered-note", textContent: p.discovered_via || "Open-web discovery" }),
          url
            ? el("a", {
                href: url,
                target: "_blank",
                rel: "noopener noreferrer",
                className: "btn btn-ghost",
                textContent: "Open Public Profile ↗",
              })
            : el("span", { className: "mini-chip", textContent: "URL unavailable" }),
        ]),
      ]
    );
  }

  function buildMatchCard(m) {
    const tier = safeTier(m.tier);
    const conf = clampConfidence(m.confidence);
    const url = safeWebUrl(m.url);
    const thumbSrc = safeImageDataUrl(m.thumbnail);
    const matched = Array.isArray(m.matched_clues) ? m.matched_clues : [];
    const diffs = Array.isArray(m.differences) ? m.differences : [];

    return el("article", { id: `card-${m.id}`, className: "match-card" }, [
      thumbSrc ? el("img", { src: thumbSrc, alt: m.title || "Closest match visual", className: "match-thumb" }) : null,
      el("div", { className: "card-top" }, [
        el("div", {}, [
          el("h3", { className: "profile-name", textContent: m.title || "Closest Match Candidate" }),
          el("div", { className: "platform-sub", textContent: `${m.platform || "Web"} · ${m.match_type || "visual match"}` }),
        ]),
        el("span", { className: `tier-pill tier-${tier}`, textContent: TIER_META[tier].short }),
      ]),
      el("div", { className: "conf-wrap" }, [
        el("div", { className: "conf-label-row" }, [
          el("span", { textContent: "Similarity / Match Confidence" }),
          el("span", { className: "mono", textContent: `${conf} / 100` }),
        ]),
        el("div", { className: "conf-track" }, [
          el("div", { className: `conf-fill tier-${tier}`, style: `width: ${conf}%` }),
        ]),
      ]),
      matched.length > 0
        ? el("div", { className: "evidence-block" }, [
            el("h4", { textContent: "Matched Clues" }),
            el("ul", { className: "bullet-list evidence" }, matched.map((x) => el("li", { textContent: x }))),
          ])
        : null,
      diffs.length > 0
        ? el("div", { className: "evidence-block" }, [
            el("h4", { textContent: "Differences / Uncertainties" }),
            el("ul", { className: "bullet-list caveats" }, diffs.map((x) => el("li", { textContent: x }))),
          ])
        : null,
      m.assessment ? el("p", { className: "seed-notes", textContent: m.assessment }) : null,
      el("div", { className: "card-footer" }, [
        el("span", { className: "discovered-note", textContent: "Verify independently before attribution" }),
        url
          ? el("a", {
              href: url,
              target: "_blank",
              rel: "noopener noreferrer",
              className: "btn btn-ghost",
              textContent: "Inspect Source ↗",
            })
          : null,
      ]),
    ]);
  }

  function renderFilteredViews() {
    const query = state.search.trim().toLowerCase();

    const matchingProfiles = sortProfiles(
      DATA.profiles.filter((p) => {
        if (state.platform !== "all" && String(p.platform || "") !== state.platform) return false;
        if (state.tier !== "all" && safeTier(p.tier) !== state.tier) return false;
        return matchesSearch(p, query);
      })
    );

    const activeProfiles = matchingProfiles.filter((p) => state.tier === "ruled-out" || safeTier(p.tier) !== "ruled-out");
    const ruledOutProfiles = matchingProfiles.filter((p) => safeTier(p.tier) === "ruled-out");

    const pGrid = document.getElementById("profiles-grid");
    pGrid.textContent = "";
    const shownPrimary = state.tier === "ruled-out" ? [] : activeProfiles;
    document.getElementById("profiles-count").textContent =
      state.tier === "ruled-out"
        ? `Showing ${ruledOutProfiles.length} ruled-out record(s) below`
        : `${shownPrimary.length} active profile(s) shown`;

    if (shownPrimary.length === 0) {
      pGrid.appendChild(el("div", { className: "empty-state", textContent: "No active profiles match the current filters." }));
    } else {
      shownPrimary.forEach((p) => pGrid.appendChild(buildProfileCard(p)));
    }

    const rSection = document.getElementById("ruled-out-section");
    const rGrid = document.getElementById("ruled-out-grid");
    rGrid.textContent = "";
    if (ruledOutProfiles.length > 0) {
      rSection.hidden = false;
      ruledOutProfiles.forEach((p) => rGrid.appendChild(buildProfileCard(p)));
      rGrid.hidden = !state.ruledExpanded;
    } else {
      rSection.hidden = true;
    }

    const matchingClosest = DATA.closest_matches
      .filter((m) => {
        if (state.platform !== "all" && String(m.platform || "") !== state.platform) return false;
        if (state.tier !== "all" && safeTier(m.tier) !== state.tier) return false;
        return matchesSearch(m, query);
      })
      .sort((a, b) => clampConfidence(b.confidence) - clampConfidence(a.confidence));

    const mGrid = document.getElementById("closest-grid");
    mGrid.textContent = "";
    document.getElementById("matches-count").textContent = `${matchingClosest.length} comparison item(s)`;
    if (matchingClosest.length === 0) {
      mGrid.appendChild(el("div", { className: "empty-state", textContent: "No closest-match comparisons match the current filters." }));
    } else {
      matchingClosest.forEach((m) => mGrid.appendChild(buildMatchCard(m)));
    }

    const logBody = document.getElementById("search-log-body");
    logBody.textContent = "";
    const filteredLogs = DATA.search_log.filter((entry) => matchesSearch(entry, query));
    document.getElementById("log-count").textContent = `${filteredLogs.length} of ${DATA.search_log.length} queries recorded`;
    if (filteredLogs.length === 0) {
      logBody.appendChild(
        el("tr", {}, [el("td", { colSpan: "6", textContent: "No search-log entries match your filter." })])
      );
    } else {
      filteredLogs.forEach((entry) => {
        const status = String(entry.status || "no-match");
        const statusClass =
          status === "hits"
            ? "status-hits"
            : status === "blocked"
            ? "status-blocked"
            : status === "partial" || status === "manual-needed"
            ? "status-partial"
            : "status-no-match";
        logBody.appendChild(
          el("tr", {}, [
            el("td", { className: "mono", textContent: `P${entry.phase || "—"}` }),
            el("td", { textContent: entry.engine || "—" }),
            el("td", { className: "mono", textContent: entry.query || "—" }),
            el("td", {}, [el("span", { className: `status-badge ${statusClass}`, textContent: status })]),
            el("td", { textContent: entry.results_summary || "—" }),
            el("td", { className: "mono", textContent: entry.timestamp ? String(entry.timestamp).slice(0, 16).replace("T", " ") : "—" }),
          ])
        );
      });
    }
  }

  function focusCard(targetId) {
    if (!targetId || targetId === "seed") return;
    const target = document.getElementById(`card-${targetId}`);
    if (!target) {
      showToast("Reset filters to view this node's card");
      return;
    }
    const ruledSection = document.getElementById("ruled-out-section");
    if (ruledSection && ruledSection.contains(target) && !state.ruledExpanded) {
      state.ruledExpanded = true;
      document.getElementById("ruled-out-grid").hidden = false;
      document.getElementById("btn-toggle-ruled").textContent = "Collapse";
    }
    target.scrollIntoView({ behavior: "smooth", block: "center" });
    target.classList.remove("card-pulse");
    void target.offsetWidth;
    target.classList.add("card-pulse");
  }

  function renderConnectionGraph() {
    const svg = document.getElementById("connection-graph");
    const section = document.getElementById("graph-section");
    svg.textContent = "";

    const nodesMap = new Map();
    nodesMap.set("seed", {
      id: "seed",
      label: "Seed Input",
      sub: (DATA.case.seed_inputs && DATA.case.seed_inputs[0] && DATA.case.seed_inputs[0].type) || "query",
      hop: 0,
      tier: "seed",
    });

    DATA.profiles.forEach((p) => {
      const hop = Number.isInteger(p.hop) ? Math.max(1, Math.min(3, p.hop)) : 1;
      nodesMap.set(p.id, {
        id: p.id,
        label: p.platform || "Profile",
        sub: p.handle || p.display_name || p.id,
        hop,
        tier: safeTier(p.tier),
      });
    });

    DATA.closest_matches.forEach((m) => {
      if (!nodesMap.has(m.id)) {
        nodesMap.set(m.id, {
          id: m.id,
          label: m.platform || "Match",
          sub: m.title || m.id,
          hop: 1,
          tier: safeTier(m.tier),
        });
      }
    });

    if (nodesMap.size <= 1) {
      section.hidden = true;
      return;
    }
    section.hidden = false;

    const columns = [[], [], [], []];
    nodesMap.forEach((node) => {
      const colIdx = Math.max(0, Math.min(3, node.hop));
      columns[colIdx].push(node);
    });

    const activeCols = columns.filter((col) => col.length > 0);
    const maxRows = Math.max(...activeCols.map((c) => c.length), 1);
    const colGap = 240;
    const rowGap = 78;
    const nodeW = 166;
    const nodeH = 50;
    const padX = 36;
    const padY = 34;
    const width = Math.max(760, activeCols.length * colGap + padX * 2 - (colGap - nodeW));
    const height = Math.max(210, maxRows * rowGap + padY * 2);

    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);

    const positions = new Map();
    activeCols.forEach((col, cIdx) => {
      const x = activeCols.length === 1 ? (width - nodeW) / 2 : padX + cIdx * ((width - padX * 2 - nodeW) / (activeCols.length - 1));
      const totalH = (col.length - 1) * rowGap + nodeH;
      const startY = (height - totalH) / 2;
      col.forEach((node, rIdx) => {
        positions.set(node.id, { x, y: startY + rIdx * rowGap, cx: x + nodeW / 2, cy: startY + rIdx * rowGap + nodeH / 2 });
      });
    });

    const edgeColor = (strength) => {
      if (strength === "strong") return "var(--tier-exact)";
      if (strength === "medium") return "var(--tier-cross)";
      if (strength === "excluded") return "var(--tier-ruled)";
      return "var(--tier-visual)";
    };

    const edgeDash = (strength) => {
      if (strength === "medium") return "6 4";
      if (strength === "weak") return "2 4";
      return null;
    };

    const tierColor = (tier) => {
      if (tier === "seed") return "var(--accent)";
      if (tier === "exact") return "var(--tier-exact)";
      if (tier === "cross-linked") return "var(--tier-cross)";
      if (tier === "visual-candidate") return "var(--tier-visual)";
      if (tier === "ruled-out") return "var(--tier-ruled)";
      return "var(--tier-unverified)";
    };

    const edgeLayer = svgEl("g", { class: "graph-edges" });
    const nodeLayer = svgEl("g", { class: "graph-nodes" });

    DATA.connections.forEach((conn) => {
      const fromPos = positions.get(conn.from);
      const toPos = positions.get(conn.to);
      if (!fromPos || !toPos) return;
      const strength = conn.strength || "weak";
      const startX = fromPos.x <= toPos.x ? fromPos.x + nodeW : fromPos.x;
      const endX = fromPos.x <= toPos.x ? toPos.x : toPos.x + nodeW;
      const midX = (startX + endX) / 2;
      const d = `M ${startX} ${fromPos.cy} C ${midX} ${fromPos.cy}, ${midX} ${toPos.cy}, ${endX} ${toPos.cy}`;
      const path = svgEl("path", {
        d,
        fill: "none",
        stroke: edgeColor(strength),
        "stroke-width": strength === "strong" ? "2.4" : "1.8",
        "stroke-dasharray": edgeDash(strength),
        opacity: strength === "excluded" ? "0.45" : "0.85",
      });
      if (conn.label) {
        path.appendChild(svgEl("title", {}, conn.label));
      }
      edgeLayer.appendChild(path);

      if (conn.label && Math.abs(endX - startX) > 40) {
        const lbl = svgEl(
          "text",
          {
            x: midX,
            y: (fromPos.cy + toPos.cy) / 2 - 6,
            "text-anchor": "middle",
            class: "graph-edge-label",
          },
          String(conn.label).slice(0, 22)
        );
        edgeLayer.appendChild(lbl);
      }
    });

    nodesMap.forEach((node) => {
      const pos = positions.get(node.id);
      if (!pos) return;
      const stroke = tierColor(node.tier);
      const shortSub = String(node.sub || "").length > 21 ? String(node.sub).slice(0, 20) + "…" : String(node.sub || "");
      const g = svgEl("g", { class: "graph-node", tabindex: "0", role: "button", "aria-label": `${node.label}: ${node.sub}` }, [
        svgEl("rect", {
          x: pos.x,
          y: pos.y,
          width: nodeW,
          height: nodeH,
          rx: 10,
          fill: node.tier === "seed" ? "var(--accent-soft)" : "var(--surface)",
          stroke,
          "stroke-width": node.tier === "seed" ? "2.2" : "1.6",
        }),
        svgEl("circle", { cx: pos.x + 14, cy: pos.y + 18, r: 4.5, fill: stroke }),
        svgEl(
          "text",
          {
            x: pos.x + 25,
            y: pos.y + 22,
            fill: "var(--ink)",
            "font-size": "12",
            "font-weight": "700",
          },
          String(node.label).slice(0, 18)
        ),
        svgEl(
          "text",
          {
            x: pos.x + 12,
            y: pos.y + 39,
            fill: "var(--ink-muted)",
            "font-size": "10.5",
            "font-family": "var(--font-mono)",
          },
          shortSub
        ),
      ]);
      g.addEventListener("click", () => focusCard(node.id));
      g.addEventListener("keydown", (evt) => {
        if (evt.key === "Enter" || evt.key === " ") {
          evt.preventDefault();
          focusCard(node.id);
        }
      });
      nodeLayer.appendChild(g);
    });

    svg.appendChild(edgeLayer);
    svg.appendChild(nodeLayer);
  }

  function initTheme() {
    const btn = document.getElementById("btn-theme");
    let saved = "light";
    try {
      const stored = localStorage.getItem("sherlock-home-theme");
      if (stored === "dark" || stored === "light") saved = stored;
    } catch (_err) {
      /* ignore storage restrictions */
    }
    applyTheme(saved);
    btn.addEventListener("click", () => {
      const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next);
      try {
        localStorage.setItem("sherlock-home-theme", next);
      } catch (_err) {
        /* ignore */
      }
    });
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    const btn = document.getElementById("btn-theme");
    if (btn) btn.textContent = theme === "dark" ? "Light Mode" : "Dark Mode";
  }

  function bindControls() {
    document.getElementById("filter-search").addEventListener("input", (e) => {
      state.search = e.target.value;
      renderFilteredViews();
    });
    document.getElementById("filter-platform").addEventListener("change", (e) => {
      state.platform = e.target.value;
      renderFilteredViews();
    });
    document.getElementById("filter-tier").addEventListener("change", (e) => {
      state.tier = e.target.value;
      renderKPIs();
      renderFilteredViews();
    });
    document.getElementById("sort-by").addEventListener("change", (e) => {
      state.sort = e.target.value;
      renderFilteredViews();
    });
    document.getElementById("btn-reset-filters").addEventListener("click", () => {
      state.search = "";
      state.platform = "all";
      state.tier = "all";
      state.sort = "confidence-desc";
      document.getElementById("filter-search").value = "";
      document.getElementById("filter-platform").value = "all";
      document.getElementById("filter-tier").value = "all";
      document.getElementById("sort-by").value = "confidence-desc";
      renderKPIs();
      renderFilteredViews();
    });

    document.getElementById("btn-toggle-ruled").addEventListener("click", (e) => {
      state.ruledExpanded = !state.ruledExpanded;
      document.getElementById("ruled-out-grid").hidden = !state.ruledExpanded;
      e.target.textContent = state.ruledExpanded ? "Collapse" : "Expand";
      e.target.setAttribute("aria-expanded", String(state.ruledExpanded));
    });

    const caseId = String((DATA.case && DATA.case.id) || "dossier").replace(/[^a-zA-Z0-9_-]/g, "-");
    document.getElementById("btn-copy-summary").addEventListener("click", () => {
      copyText(buildMarkdownSummary(), "Markdown summary");
    });
    document.getElementById("btn-export-md").addEventListener("click", () => {
      triggerDownload(`sherlock-${caseId}.md`, buildMarkdownSummary(), "text/markdown;charset=utf-8");
      showToast("Exported Markdown summary");
    });
    document.getElementById("btn-export-json").addEventListener("click", () => {
      triggerDownload(`sherlock-${caseId}.json`, JSON.stringify(DATA, null, 2), "application/json;charset=utf-8");
      showToast("Exported JSON dossier");
    });
    document.getElementById("btn-print").addEventListener("click", () => {
      window.print();
    });
  }

  function init() {
    initTheme();
    renderHeader();
    renderKPIs();
    renderSeedSection();
    populatePlatformFilter();
    renderConnectionGraph();
    bindControls();
    renderFilteredViews();
  }

  init();
})();
