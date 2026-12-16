"use strict";

// Report text is always inserted as plain text, never as HTML, so a report
// can't add code to the page.
function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function formatDate(date, options) {
  return new Date(date + "T00:00:00Z").toLocaleDateString("en-GB", { timeZone: "UTC", ...options });
}

const longDate = { weekday: "long", day: "numeric", month: "long", year: "numeric" };
const shortDate = { day: "numeric", month: "short", year: "numeric" };

function story(item, isTop) {
  const article = el("article", "", isTop ? "top" : "");
  article.append(el("h3", item.title));

  const meta = el("p", "", "meta");
  const color = item.status === "Confirmed" ? " status-label--info" : "";
  meta.append(el("span", item.status, "status-label" + color));
  if (item.update) meta.append(el("span", "Update to an earlier story"));
  article.append(meta, el("p", item.summary, "summary"));

  if (item.url.startsWith("https://")) {
    const line = el("p");
    const link = el("a", "Read it at " + item.source);
    link.href = item.url;
    link.rel = "noopener noreferrer";
    line.append(link);
    article.append(line);
  }
  return article;
}

function showReport(report) {
  const main = document.getElementById("report");
  main.replaceChildren(el("h1", formatDate(report.date, longDate)));
  document.title = "Morning Breach: " + formatDate(report.date, shortDate);

  if (report.notice) main.append(el("p", report.notice, "notification notification--info"));
  if (report.top) main.append(story(report.top, true));

  for (const [heading, items] of [
    ["Organizations hit", report.organizations],
    ["Software being attacked now", report.software],
  ]) {
    if (!items.length) continue;
    main.append(el("h2", heading), ...items.map((item) => story(item, false)));
  }

  if (report.actions.length) {
    const list = el("ul", "", "actions");
    for (const action of report.actions) {
      const row = el("li");
      row.append(el("strong", action.who + ": "), action.what);
      list.append(row);
    }
    main.append(el("h2", "What you should do"), list);
  }

  main.append(el("p", "Source check: " + report.source_check, "source-check"));
}

function showArchive(dates, current) {
  const rows = dates.map((date) => {
    const row = el("li");
    const link = el("a", formatDate(date, shortDate));
    link.href = "?date=" + date;
    if (date === current) link.setAttribute("aria-current", "page");
    row.append(link);
    return row;
  });
  document.getElementById("archive-list").replaceChildren(...rows);
}

async function getJson(path) {
  const response = await fetch(path, { cache: "no-cache" });
  if (!response.ok) throw new Error(path + " returned " + response.status);
  return response.json();
}

async function start() {
  const main = document.getElementById("report");
  try {
    const dates = await getJson("reports/index.json");
    const wanted = new URLSearchParams(location.search).get("date");
    const date = wanted || dates[0];
    showArchive(dates, date);
    if (!dates.includes(date)) {
      main.replaceChildren(el("h1", "No report for that date"), el("p", "Choose one from the list of past reports."));
      return;
    }
    showReport(await getJson("reports/" + date + ".json"));
  } catch (error) {
    console.error(error);
    main.replaceChildren(el("h1", "The report couldn't be loaded"), el("p", "Please try again in a few minutes."));
  }
}

start();
