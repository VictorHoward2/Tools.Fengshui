const form = document.querySelector("#birth-form");
const chart = document.querySelector("#chart");
const details = document.querySelector("#palace-details");
const subtitle = document.querySelector("#result-subtitle");
const printButton = document.querySelector("#print");
const sampleButton = document.querySelector("#sample");
const submitButton = form.querySelector("[type=submit]");
const errorMessage = document.querySelector("#form-error");
const leapField = document.querySelector("#leap-field");
const yearForm = document.querySelector("#year-form");
const yearInput = document.querySelector("#view-year");
const yearError = document.querySelector("#year-error");
const natalButton = document.querySelector("#natal-view");
const annualButton = document.querySelector("#annual-view");
const annualSummary = document.querySelector("#annual-summary");
const expandButton = document.querySelector("#expand-chart");
const birthPanel = document.querySelector("#birth-panel");
const workspace = document.querySelector("#lap-la-so");
const relationToggle = document.querySelector("#relation-toggle");
const relationKey = document.querySelector("#relation-key");
const submitLabel = submitButton.querySelector(".submit-label");
let currentChart;
let lastBirth;
let currentIsSample = true;
let selectedPalaceId;
let showAnnual = false;

const sample = {
  name: "Nguyễn Minh An", day: 15, month: 5, year: 1990,
  time: "08:30", calendar: "solar", gender: "male", leap: false,
};
const topics = {
  "Mệnh": "Cung Mệnh là điểm bắt đầu để đọc lá số, gắn với tính cách và cách thể hiện bản thân.",
  "Phụ Mẫu": "Cung này nói về cha mẹ và mối quan hệ với người nuôi dưỡng.",
  "Phúc Đức": "Cung này gắn với nền nếp gia đình, họ hàng và đời sống tinh thần.",
  "Điền Trạch": "Cung này gắn với nhà ở, đất đai và môi trường sống.",
  "Quan Lộc": "Cung này gắn với công việc, nghề nghiệp và vai trò trong xã hội.",
  "Nô Bộc": "Cung này gắn với bạn bè, đồng nghiệp và những người cùng làm việc.",
  "Thiên Di": "Cung này gắn với việc đi xa và cách tương tác với môi trường bên ngoài.",
  "Tật Ách": "Trong Tử Vi, cung này đề cập đến thể trạng và các trở ngại trong đời sống.",
  "Tài Bạch": "Cung này gắn với cách tạo thu nhập, chi tiêu và quản lý tài sản.",
  "Tử Tức": "Cung này nói về con cái và mối quan hệ với thế hệ sau.",
  "Phu Thê": "Cung này gắn với hôn nhân và mối quan hệ bạn đời.",
  "Huynh Đệ": "Cung này nói về anh chị em và quan hệ giữa những người cùng thế hệ trong gia đình.",
};
const grades = { M: "Miếu", V: "Vượng", Đ: "Đắc", B: "Bình", H: "Hãm" };
const elements = { K: "Kim", M: "Mộc", T: "Thủy", H: "Hỏa", O: "Thổ" };
const palaceSlots = [1, 2, 3, 4, 5, 8, 9, 12, 13, 14, 15, 16];

function element(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}

function starLabel(star, fullGrade = false) {
  const label = element("span", "star-name", star.name);
  label.dataset.element = star.element;
  label.title = [elements[star.element], grades[star.grade]].filter(Boolean).join(" · ");
  if (star.grade) {
    label.append(element("span", "star-grade", fullGrade ? grades[star.grade] : star.grade));
  }
  return label;
}

function showPalace(palace, moveFocus = false) {
  selectedPalaceId = palace.id;
  for (const button of chart.querySelectorAll(".palace")) {
    const distance = (Number(button.dataset.id) - palace.id + 12) % 12;
    button.setAttribute("aria-pressed", String(distance === 0));
    if (distance === 4 || distance === 8) button.dataset.relation = "trine";
    else if (distance === 6) button.dataset.relation = "opposite";
    else delete button.dataset.relation;
  }
  const reading = element("div", "reading");
  const top = element("div", "detail-header");
  const heading = element("h3", "", `${palace.name} · ${palace.canChi || palace.branch}`);
  heading.id = "palace-heading";
  const back = element("a", "secondary chart-back", "Về 12 cung");
  back.href = "#chart";
  back.addEventListener("click", (event) => {
    event.preventDefault();
    const button = chart.querySelector(`[data-id="${palace.id}"]`);
    button.focus();
    button.scrollIntoView({ block: "nearest" });
  });
  top.append(heading, back);
  reading.append(top);
  if (topics[palace.name]) reading.append(element("p", "subtext", topics[palace.name]));
  const tags = element("p", "detail-tags");
  tags.textContent = [
    palace.body && "Thân cư tại đây",
    palace.polarity && `${palace.polarity} ${palace.element}`,
    palace.stage && `Tràng Sinh · ${palace.stage}`,
    `Đại hạn ${palace.decade}–${palace.decade + 9} tuổi`,
    palace.minorBranch && `Tiểu hạn ${palace.minorBranch}`,
    palace.tuan && "Tuần",
    palace.triet && "Triệt",
  ].filter(Boolean).join(" · ");
  reading.append(tags);
  if (currentChart?.reading) {
    reading.append(reportLink("Đọc luận giải cung này", readingAnchor(palace.id), "reading-detail-link"));
  }

  const lists = element("div", "star-lists");
  const groups = [
    ["Chính tinh", palace.stars.filter((star) => star.main), "Vô chính diệu"],
    ["Phụ tinh", palace.stars.filter((star) => !star.main), "Không có phụ tinh"],
  ];
  if (showAnnual) groups.push(["Sao lưu", palace.annualStars || [], "Không có sao lưu"]);
  for (const [title, stars, empty] of groups) {
    const group = element("div");
    group.append(element("h4", "", title));
    if (stars.length === 0) group.append(element("p", "subtext", empty));
    else {
      const list = element("ul");
      for (const star of stars) {
        const item = element("li");
        item.append(starLabel(star, true));
        list.append(item);
      }
      group.append(list);
    }
    lists.append(group);
  }
  details.replaceChildren(reading, lists);
  details.hidden = false;
  if (moveFocus) {
    details.focus({ preventScroll: true });
    details.scrollIntoView({ block: "start" });
  }
}

function createPalace(palace, index) {
  const button = element("button", "palace");
  button.type = "button";
  const gridPosition = palaceSlots[index] - 1;
  button.style.gridRow = Math.floor(gridPosition / 4) + 1;
  button.style.gridColumn = gridPosition % 4 + 1;
  button.style.setProperty("--enter-order", index + 1);
  button.dataset.id = palace.id;
  button.setAttribute("aria-label", `Xem cung ${palace.name} tại ${palace.canChi || palace.branch}`);
  button.setAttribute("aria-controls", "palace-details");
  const top = element("span", "palace-top");
  const age = element("span", "decade", `${palace.decade}–${palace.decade + 9}`);
  age.title = "Tuổi đại hạn";
  top.append(element("span", "branch", palace.canChi || palace.branch), age);
  const title = element("span", "palace-title", palace.name);
  if (palace.body) title.append(element("span", "mini-tag", "Thân"));
  const mainStars = palace.stars.filter((star) => star.main);
  const secondaryStars = palace.stars.filter((star) => !star.main);
  const main = element("span", "main-stars");
  if (!mainStars.length) main.append(element("span", "no-main", "Vô chính diệu"));
  for (const star of mainStars) main.append(starLabel(star));
  const secondary = element("span", "other-stars");
  for (const star of secondaryStars) secondary.append(starLabel(star));
  button.append(top, title, main, secondary);
  if (showAnnual && palace.annualStars?.length) {
    const annual = element("span", "annual-stars");
    for (const star of palace.annualStars) annual.append(starLabel(star));
    button.append(annual);
  }
  const bottom = element("span", "palace-bottom");
  bottom.append(element("span", "", [palace.polarity && `${palace.polarity} ${palace.element}`, palace.stage].filter(Boolean).join(" · ")));
  const markers = element("span", "palace-markers");
  if (palace.tuan) markers.append(element("span", "palace-tuan", "Tuần"));
  if (palace.triet) markers.append(element("span", "palace-triet", "Triệt"));
  if (showAnnual && palace.minorBranch === currentChart.annual?.branch) {
    button.classList.add("has-minor");
    markers.append(element("span", "palace-minor", "Tiểu hạn"));
  }
  if (markers.childElementCount) bottom.append(markers);
  button.append(bottom);
  button.addEventListener("click", () => showPalace(palace, true));
  return button;
}

function render(record, isSample, preserveSelection = false) {
  currentChart = record;
  const center = element("div", "center");
  center.append(element("p", "center-caption", "THIÊN BÀN"), element("h3", "", record.name || "Bản mệnh"));
  const bodyPalace = record.palaces.find((palace) => palace.body);
  const lifePalace = record.palaces.find((palace) => palace.id === record.lifeId);
  const pillars = element("dl", "center-pillars");
  const info = element("dl", "center-info");
  const rows = [
    ["Âm dương", record.polarity], ["Nạp âm", record.element],
    ["Cục", record.bureau], ["Mệnh–Cục", record.elementRelation],
    ["Chủ Mệnh", record.lifeLord], ["Chủ Thân", record.bodyLord],
    ["Mệnh tại", lifePalace.branch], ["Thân cư", bodyPalace.name],
  ];
  function appendField(list, label, value) {
    if (!value) return;
    const item = element("div");
    item.append(element("dt", "", label), element("dd", "", value));
    list.append(item);
  }
  for (const [label, value] of [
    ["Năm", record.year], ["Tháng", record.birthPillars?.month],
    ["Ngày", record.birthPillars?.day], ["Giờ", record.birthPillars?.hour || record.hourBranch],
  ]) appendField(pillars, label, value);
  for (const [label, value] of rows) appendField(info, label, value);
  center.append(
    element("p", "center-dates", `${record.solar} dương · ${record.lunar} âm · ${record.time}`),
    pillars, info,
  );
  chart.replaceChildren(center, ...record.palaces.map(createPalace));
  const selected = preserveSelection && record.palaces.find((palace) => palace.id === selectedPalaceId);
  showPalace(selected || lifePalace);
  chart.hidden = false;
  document.querySelector("#chart-toolbar").hidden = !record.annual;
  document.querySelector("#chart-legend").hidden = false;
  printButton.hidden = false;
  expandButton.hidden = false;
  if (record.annual) {
    const year = record.annual;
    yearInput.min = year.minYear;
    yearInput.value = year.year;
    const minor = record.palaces.find((palace) => palace.minorBranch === year.branch);
    annualSummary.textContent = [`${year.year} · ${year.canChi}`, `${year.age} tuổi mụ`, minor && `Tiểu hạn tại ${minor.name}`].filter(Boolean).join(" · ");
  }
  renderDetailedReading(record, isSample, preserveSelection);
  subtitle.textContent = isSample ? "Lá số mẫu · Chọn một cung để xem chi tiết" : "Chọn một cung để xem chi tiết";
}

async function requestChart(data, isSample, updatingYear = false) {
  if (submitButton.disabled) return false;
  const notice = updatingYear ? yearError : errorMessage;
  const isPersonalRequest = !isSample && !updatingYear;
  notice.hidden = true;
  submitButton.disabled = true;
  sampleButton.disabled = true;
  if (isPersonalRequest) {
    submitLabel.textContent = "Đang lập lá số…";
    submitButton.classList.add("is-loading");
  }
  yearForm.querySelector("button").disabled = true;
  chart.setAttribute("aria-busy", "true");
  try {
    const response = await fetch("/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...data, includeReading: true }),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    if (!updatingYear) {
      lastBirth = data;
      currentIsSample = isSample;
      yearError.hidden = true;
    }
    render(result, isSample, updatingYear);
    return true;
  } catch (error) {
    notice.textContent = error instanceof TypeError || error instanceof SyntaxError
      ? "Không thể kết nối máy chủ. Hãy thử lại." : error.message;
    notice.hidden = false;
    if (chart.hidden) subtitle.textContent = "Chưa có lá số để hiển thị.";
    return false;
  } finally {
    chart.removeAttribute("aria-busy");
    submitButton.disabled = false;
    sampleButton.disabled = false;
    yearForm.querySelector("button").disabled = false;
    submitLabel.textContent = "Lập lá số";
    submitButton.classList.remove("is-loading");
  }
}

form.addEventListener("change", () => {
  const lunar = form.elements.calendar.value === "lunar";
  leapField.hidden = !lunar;
  form.elements.leap.disabled = !lunar;
  form.elements.day.max = lunar ? 30 : 31;
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const fields = new FormData(form);
  const data = Object.fromEntries(fields);
  for (const key of ["day", "month", "year"]) data[key] = Number(data[key]);
  data.leap = fields.has("leap");
  if (await requestChart(data, false) && window.matchMedia("(max-width: 1100px)").matches) {
    document.querySelector(".results").scrollIntoView();
  }
});

sampleButton.addEventListener("click", () => requestChart(sample, true));
printButton.addEventListener("click", () => window.print());
function setAnnualMode(enabled) {
  if (!currentChart?.annual || showAnnual === enabled) return;
  showAnnual = enabled;
  natalButton.setAttribute("aria-pressed", String(!enabled));
  annualButton.setAttribute("aria-pressed", String(enabled));
  yearForm.hidden = !enabled;
  annualSummary.hidden = !enabled;
  yearError.hidden = true;
  render(currentChart, currentIsSample, true);
}
natalButton.addEventListener("click", () => setAnnualMode(false));
annualButton.addEventListener("click", () => setAnnualMode(true));
yearForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (lastBirth) requestChart({ ...lastBirth, viewYear: Number(yearInput.value) }, currentIsSample, true);
});

function setExpanded(expanded) {
  birthPanel.hidden = expanded;
  workspace.classList.toggle("is-expanded", expanded);
  expandButton.setAttribute("aria-expanded", String(!expanded));
  expandButton.textContent = expanded ? "Hiện thông tin sinh" : "Mở rộng lá số";
}
expandButton.addEventListener("click", () => setExpanded(!birthPanel.hidden));
document.querySelector("#birth-link").addEventListener("click", () => setExpanded(false));
document.querySelector("#hero-start").addEventListener("click", () => setExpanded(false));
document.querySelector("#hero-sample").addEventListener("click", async (event) => {
  event.preventDefault();
  if (!currentIsSample || !currentChart) await requestChart(sample, true);
  document.querySelector("#result-title").focus({ preventScroll: true });
  document.querySelector(".results").scrollIntoView({ block: "start" });
});
relationToggle.addEventListener("click", () => {
  const enabled = relationToggle.getAttribute("aria-pressed") !== "true";
  relationToggle.setAttribute("aria-pressed", String(enabled));
  chart.dataset.highlightRelations = String(enabled);
  relationKey.hidden = !enabled;
});
document.querySelector("#guide-link").addEventListener("click", () => {
  document.querySelector("#huong-dan").open = true;
});
requestChart(sample, true);
