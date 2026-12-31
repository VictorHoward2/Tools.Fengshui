const report = document.querySelector("#luan-giai");
const reportContent = document.querySelector("#reading-content");
const reportIndex = document.querySelector("#reading-index");
const reportTitle = document.querySelector("#reading-title");
const readingLinks = [document.querySelector("#open-reading"), document.querySelector("#reading-nav")];
let renderedReading;
let openBeforePrint;

function readingAnchor(id) {
  return `reading-palace-${id}`;
}

function openReadingTarget(id) {
  const target = document.getElementById(id);
  if (!target || report.hidden) return;
  const disclosure = target instanceof HTMLDetailsElement ? target : target.closest("details");
  if (disclosure) disclosure.open = true;
  (disclosure?.querySelector("summary") || target).focus({ preventScroll: true });
  target.scrollIntoView({ block: "start" });
}

function reportLink(label, id, className = "") {
  const link = element("a", className, label);
  link.href = `#${id}`;
  link.addEventListener("click", (event) => {
    event.preventDefault();
    openReadingTarget(id);
  });
  return link;
}

function reportText(text) {
  return element("p", "", text);
}

function reportSection(title, id) {
  const section = element("section", "report-section");
  const heading = element("h3", "report-heading", title);
  if (id) {
    heading.id = id;
    heading.tabIndex = -1;
  }
  section.append(heading);
  return section;
}

function disclosure(title, position, id) {
  const detail = element("details", "report-disclosure");
  if (id) detail.id = id;
  const summary = element("summary", "report-summary");
  summary.append(element("span", "", title), element("span", "report-position", position));
  detail.append(summary);
  return detail;
}

function labelParagraph(label, text) {
  const paragraph = element("p");
  paragraph.append(element("strong", "", label), document.createTextNode(" " + text));
  return paragraph;
}

function starNotes(stars) {
  const notes = element("dl", "report-star-notes");
  for (const star of stars) {
    const name = element("dt", "", star.title);
    if (star.grade) name.append(element("span", "report-grade", star.grade));
    notes.append(name, element("dd", "", star.text));
  }
  return notes;
}

function reportPalace(palace) {
  const card = disclosure(palace.title, palace.position, readingAnchor(palace.id));
  const content = element("div", "report-body");
  content.append(reportText(palace.subject), reportText(palace.context));

  const principals = element("div", "report-principals");
  for (const star of palace.principal) {
    const section = element("section", "report-principal");
    const heading = element("h4", "", star.title);
    if (star.grade) heading.append(element("span", "report-grade", star.grade.name));
    section.append(
      heading, element("p", "report-theme", star.theme),
      labelParagraph("Cách phát huy.", star.expression),
      labelParagraph("Điểm cần để ý.", star.tension),
      labelParagraph("Liên hệ với cung.", star.application),
    );
    if (star.grade) section.append(labelParagraph("Cách đọc độ sáng.", star.grade.text));
    principals.append(section);
  }
  if (palace.principal.length) content.append(element("h4", "", "Chính tinh tại cung"), principals);
  for (const facet of palace.facets) content.append(reportText(facet));

  if (palace.secondary.length) {
    content.append(element("h4", "", "Phụ tinh và Tứ Hóa"), starNotes(palace.secondary));
  }
  content.append(element("h4", "", "Tam hợp và xung chiếu"));
  const connections = element("ul", "report-connections");
  for (const connection of palace.connections) {
    const item = element("li");
    item.append(
      element("span", "report-relation", connection.label),
      reportLink(connection.palace, readingAnchor(connection.id)),
      reportText(connection.text),
    );
    connections.append(item);
  }
  content.append(connections);
  content.append(element("h4", "", "Vòng Tràng Sinh và vận"), reportText(palace.rhythm));
  content.append(labelParagraph("Câu hỏi tự đối chiếu.", palace.question));
  card.append(content);
  return card;
}

function reportAnnual(annual) {
  const section = reportSection("Luận giải năm xem", "reading-annual");
  const intro = element("div", "report-annual-intro");
  intro.append(
    element("h4", "", annual.title), reportText(annual.intro), reportText(annual.minorContext),
    reportText("Đọc sao lưu trong phạm vi năm đã chọn, cùng tiểu hạn, đại hạn và bộ sao gốc của cung. Các diễn giải dưới đây là chủ đề để quan sát trong năm."),
  );
  const yearLink = element("button", "secondary", "Đổi năm xem");
  yearLink.type = "button";
  yearLink.addEventListener("click", () => {
    document.querySelector("#annual-view").click();
    const field = document.querySelector("#view-year");
    field.focus();
    field.scrollIntoView({ block: "center" });
  });
  intro.append(yearLink);
  section.append(intro);
  for (const palace of annual.palaces) {
    const card = disclosure(palace.title, palace.position);
    const body = element("div", "report-body");
    body.append(reportText(palace.context), starNotes(palace.stars));
    body.append(reportLink("Xem cung gốc", readingAnchor(palace.id), "report-return"));
    card.append(body);
    section.append(card);
  }
  return section;
}

function renderDetailedReading(record, isSample, preserveSelection) {
  const reading = record.reading;
  report.hidden = !reading;
  for (const link of readingLinks) link.hidden = !reading;
  if (!reading || renderedReading === reading) return;
  renderedReading = reading;

  const openIds = new Set(preserveSelection
    ? [...reportContent.querySelectorAll(".report-disclosure[open][id]")].map((item) => item.id)
    : [readingAnchor(record.lifeId)]);
  document.querySelector("#reading-subtitle").textContent = [
    isSample && "Lá số mẫu", record.name, `${record.solar} · ${record.time} · ${record.year}`,
  ].filter(Boolean).join(" · ");
  const index = [
    reportLink("Tổng quan", "reading-overview"),
    ...reading.palaces.map((palace) => reportLink(palace.title, readingAnchor(palace.id))),
    reportLink("Năm xem", "reading-annual"),
  ];
  reportIndex.replaceChildren(...index);

  const overview = reportSection("Tổng quan", "reading-overview");
  const grid = element("div", "report-overview");
  for (const topic of reading.overview) {
    const card = element("section", "report-intro-card");
    card.append(element("h4", "", topic.title), reportText(topic.text));
    grid.append(card);
  }
  overview.append(grid);

  const natal = reportSection("Luận giải từng cung");
  for (const palace of reading.palaces) {
    const item = reportPalace(palace);
    item.open = openIds.has(item.id);
    natal.append(item);
  }
  reportContent.replaceChildren(overview, natal, reportAnnual(reading.annual));
}

for (const link of readingLinks) {
  link.addEventListener("click", (event) => {
    if (report.hidden) return;
    event.preventDefault();
    openReadingTarget(reportTitle.id);
  });
}

document.querySelector("#print-reading").addEventListener("click", () => {
  const disclosures = [...reportContent.querySelectorAll("details")];
  openBeforePrint = disclosures.map((item) => [item, item.open]);
  for (const item of disclosures) item.open = true;
  document.body.classList.add("print-full-reading");
  window.print();
});

window.addEventListener("afterprint", () => {
  document.body.classList.remove("print-full-reading");
  for (const [item, open] of openBeforePrint || []) item.open = open;
  openBeforePrint = undefined;
});
