const form = document.querySelector("#birth-form");
const chart = document.querySelector("#chart");
const details = document.querySelector("#palace-details");
const subtitle = document.querySelector("#result-subtitle");
const printButton = document.querySelector("#print");
const sampleButton = document.querySelector("#sample");
const submitButton = form.querySelector("[type=submit]");
const errorMessage = document.querySelector("#form-error");
const leapField = document.querySelector("#leap-field");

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
const palaceSlots = [1, 2, 3, 4, 5, 8, 9, 12, 13, 14, 15, 16];

function element(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}

function starName(star, fullGrade = false) {
  return star.grade ? `${star.name} (${fullGrade ? grades[star.grade] : star.grade})` : star.name;
}

function showPalace(palace) {
  for (const button of chart.querySelectorAll(".palace")) {
    button.setAttribute("aria-pressed", String(Number(button.dataset.id) === palace.id));
  }
  const reading = element("div", "reading");
  const heading = element("h3", "", `${palace.name} · ${palace.branch}`);
  reading.append(heading);
  if (topics[palace.name]) reading.append(element("p", "subtext", topics[palace.name]));
  const tags = element("p", "detail-tags");
  tags.textContent = [
    palace.body && "Thân cư tại đây",
    palace.stage,
    `Đại hạn ${palace.decade} tuổi`,
    palace.tuan && "Tuần",
    palace.triet && "Triệt",
  ].filter(Boolean).join(" · ");
  reading.append(tags);

  const lists = element("div", "star-lists");
  for (const [main, title] of [[true, "Chính tinh"], [false, "Phụ tinh"]]) {
    const group = element("div");
    group.append(element("h4", "", title));
    const stars = palace.stars.filter((star) => star.main === main);
    if (stars.length === 0) group.append(element("p", "subtext", main ? "Vô chính diệu" : "Không có phụ tinh"));
    else {
      const list = element("ul");
      for (const star of stars) list.append(element("li", "", starName(star, true)));
      group.append(list);
    }
    lists.append(group);
  }
  details.replaceChildren(reading, lists);
  details.hidden = false;
}

function createPalace(palace, index) {
  const button = element("button", "palace");
  button.type = "button";
  const gridPosition = palaceSlots[index] - 1;
  button.style.gridRow = Math.floor(gridPosition / 4) + 1;
  button.style.gridColumn = gridPosition % 4 + 1;
  button.dataset.id = palace.id;
  button.setAttribute("aria-label", `Xem cung ${palace.name} tại ${palace.branch}`);
  button.setAttribute("aria-controls", "palace-details");
  const top = element("span", "palace-top");
  top.append(element("span", "branch", palace.branch), element("span", "decade", palace.decade));
  const title = element("span", "palace-title", palace.name);
  if (palace.body) title.append(element("span", "mini-tag", "Thân"));
  const mainStars = palace.stars.filter((star) => star.main);
  const secondaryStars = palace.stars.filter((star) => !star.main);
  const main = element("span", "main-stars");
  if (!mainStars.length) main.append(element("span", "no-main", "Vô chính diệu"));
  for (const star of mainStars) main.append(element("span", "", starName(star)));
  const secondary = element("span", "other-stars");
  secondary.textContent = secondaryStars.map((star) => starName(star)).join(" · ");
  const bottom = element("span", "palace-bottom", [palace.stage, palace.tuan && "Tuần", palace.triet && "Triệt"].filter(Boolean).join(" · "));
  button.append(top, title, main, secondary, bottom);
  button.addEventListener("click", () => {
    showPalace(palace);
    if (window.matchMedia("(max-width: 520px)").matches) {
      details.focus({ preventScroll: true });
      details.scrollIntoView({ block: "nearest" });
    }
  });
  return button;
}

function render(record, isSample) {
  const center = element("div", "center");
  center.append(element("span", "center-star", "✧"), element("h3", "", record.name || "Bản mệnh"));
  center.append(element("p", "center-caption", `${record.year} · ${record.polarity}`));
  const info = element("dl");
  const bodyPalace = record.palaces.find((palace) => palace.body);
  const lifePalace = record.palaces.find((palace) => palace.id === record.lifeId);
  for (const [label, value] of [
    ["Dương lịch", record.solar], ["Âm lịch", record.lunar],
    ["Giờ sinh", `${record.time} · giờ ${record.hourBranch}`],
    ["Bản mệnh", record.element], ["Cục", record.bureau],
    ["Mệnh tại", lifePalace.branch], ["Thân cư", bodyPalace.name],
  ]) {
    const item = element("div");
    item.append(element("dt", "", label), element("dd", "", value));
    info.append(item);
  }
  center.append(info);
  chart.replaceChildren(center, ...record.palaces.map(createPalace));
  showPalace(lifePalace);
  chart.hidden = false;
  document.querySelector("#chart-legend").hidden = false;
  printButton.hidden = false;
  subtitle.textContent = isSample ? "Lá số mẫu · Chọn một cung để xem chi tiết" : "Chọn một cung để xem chi tiết";
}

async function requestChart(data, isSample) {
  errorMessage.hidden = true;
  submitButton.disabled = true;
  sampleButton.disabled = true;
  chart.setAttribute("aria-busy", "true");
  try {
    const response = await fetch("/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    render(result, isSample);
    return true;
  } catch (error) {
    errorMessage.textContent = error instanceof TypeError || error instanceof SyntaxError
      ? "Không thể kết nối máy chủ. Hãy thử lại." : error.message;
    errorMessage.hidden = false;
    if (chart.hidden) subtitle.textContent = "Chưa có lá số để hiển thị.";
    return false;
  } finally {
    chart.removeAttribute("aria-busy");
    submitButton.disabled = false;
    sampleButton.disabled = false;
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
  if (await requestChart(data, false) && window.matchMedia("(max-width: 850px)").matches) {
    document.querySelector(".results").scrollIntoView();
  }
});

sampleButton.addEventListener("click", () => requestChart(sample, true));
printButton.addEventListener("click", () => window.print());
document.querySelector("#guide-link").addEventListener("click", () => {
  document.querySelector("#huong-dan").open = true;
});
requestChart(sample, true);
