const API_BASE_URL = "http://127.0.0.1:8000"; // Change this URL for deployment if needed.
const form = document.querySelector("#priceForm");
const grLivArea = document.querySelector("#grLivArea");
const overallQual = document.querySelector("#overallQual");
const grLivAreaValue = document.querySelector("#grLivAreaValue");
const overallQualValue = document.querySelector("#overallQualValue");
const priceOutput = document.querySelector("#priceOutput");
const confidenceText = document.querySelector("#confidenceText");
const meterFill = document.querySelector("#meterFill");
const canvas = document.querySelector("#priceCanvas");
const ctx = canvas.getContext("2d");

const currency = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

function numberValue(id) {
  return Number(document.querySelector(`#${id}`).value || 0);
}

async function getPrediction(payload) {
  try {
    const response = await fetch(`${API_BASE_URL}/predict`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error(`API error ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.warn("Prediction API unavailable:", error);
    return null;
  }
}

function buildContributions(values) {
  return [
    { label: "Area", value: values.grLivArea * 84 },
    { label: "Quality", value: Math.pow(values.overallQual, 1.45) * 8200 },
    { label: "Basement", value: values.totalBsmtSf * 32 },
    { label: "Garage", value: values.garageCars * 11800 },
    { label: "Bathrooms", value: values.fullBath * 13500 + values.halfBath * 7000 },
    { label: "Extras", value: values.fireplaces * 8500 + (values.poolArea > 0 ? 18000 : 0) },
  ];
}

function drawChart(contributions) {
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  const max = Math.max(...contributions.map((item) => Math.max(item.value, 1)));
  const colors = ["#52c2a7", "#ffd36a", "#d95d39", "#7aa3ff", "#b8870b", "#81b56d"];
  const barWidth = 42;
  const gap = 26;
  const chartBottom = 150;

  ctx.font = "700 12px Inter, system-ui, sans-serif";
  ctx.textAlign = "center";

  contributions.forEach((item, index) => {
    const height = Math.max(12, (item.value / max) * 112);
    const x = 34 + index * (barWidth + gap);
    const y = chartBottom - height;

    ctx.fillStyle = colors[index % colors.length];
    ctx.fillRect(x, y, barWidth, height);
    ctx.fillStyle = "rgba(255,255,255,0.88)";
    ctx.fillText(item.label, x + barWidth / 2, 176);
  });
}

async function update() {
  const values = {
    overallQual: numberValue("overallQual"),
    grLivArea: numberValue("grLivArea"),
    totalBsmtSf: numberValue("totalBsmtSf"),
    garageCars: numberValue("garageCars"),
    fullBath: numberValue("fullBath"),
    halfBath: numberValue("halfBath"),
    fireplaces: numberValue("fireplaces"),
    poolArea: numberValue("poolArea"),
    yearRemodAdd: numberValue("yearRemodAdd"),
    yearBuilt: numberValue("yearBuilt"),
  };

  grLivAreaValue.textContent = `${values.grLivArea} sq ft`;
  overallQualValue.textContent = `${values.overallQual} / 10`;

  const apiResponse = await getPrediction({
    overall_qual: values.overallQual,
    gr_liv_area: values.grLivArea,
    total_bsmt_sf: values.totalBsmtSf,
    garage_cars: values.garageCars,
    full_bath: values.fullBath,
    half_bath: values.halfBath,
    fireplaces: values.fireplaces,
    pool_area: values.poolArea,
    year_remod_add: values.yearRemodAdd,
    year_built: values.yearBuilt,
  });

  if (apiResponse && typeof apiResponse.predicted_price === "number") {
    priceOutput.textContent = currency.format(apiResponse.predicted_price);
    confidenceText.textContent = `Model: ${apiResponse.model}`;
  } else {
    const fallbackPrice = Math.max(65000, Math.round((values.grLivArea * 85 + values.overallQual * 15000 + values.totalBsmtSf * 30 + values.garageCars * 12000 + values.fullBath * 14000 + values.halfBath * 7000 + values.fireplaces * 9000 + (values.poolArea > 0 ? 18000 : 0) - Math.min((values.yearRemodAdd - values.yearBuilt) * 850, 42000)) / 1000) * 1000);
    priceOutput.textContent = currency.format(fallbackPrice);
    confidenceText.textContent = "API unavailable; using local estimate.";
  }

  const contributions = buildContributions(values);
  meterFill.style.width = `${Math.min(100, Math.max(10, Math.round(values.grLivArea / 50)))}%`;
  drawChart(contributions);
}

form.addEventListener("input", () => {
  update();
});

update();
