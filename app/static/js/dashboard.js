"use strict";

const COLOR_INGRESSOS = "#257DE0";
const COLOR_DESPESES = "#F47230";
const COLOR_FONS = "#ffffff";
const COLOR_GRAELLA = "#e5e7eb";

const formatEuros = new Intl.NumberFormat("ca-ES", {
  style: "currency",
  currency: "EUR",
  useGrouping: "always",
});

// L'API retorna cèntims; només es converteixen a euros per mostrar-los.
function euros(centims) {
  return formatEuros.format(centims / 100);
}

function dibuixaCategories(canvas, perCategoria) {
  new Chart(canvas, {
    type: "pie",
    data: {
      // L'import a la llegenda evita dependre només del color.
      labels: perCategoria.map((c) => `${c.categoria}: ${euros(c.total_centims)}`),
      datasets: [
        {
          data: perCategoria.map((c) => c.total_centims),
          backgroundColor: perCategoria.map((c) => c.color),
          borderColor: COLOR_FONS,
          borderWidth: 2,
        },
      ],
    },
    options: {
      maintainAspectRatio: false,
      plugins: {
        legend: { position: "right" },
        tooltip: { callbacks: { label: (punt) => ` ${punt.label}` } },
      },
    },
  });
}

function dibuixaEvolucio(canvas, evolucio) {
  const serie = (label, clau, color) => ({
    label,
    data: evolucio.map((m) => m[clau]),
    backgroundColor: color,
    borderRadius: 4,
    maxBarThickness: 24,
  });
  new Chart(canvas, {
    type: "bar",
    data: {
      labels: evolucio.map((m) => m.mes),
      datasets: [
        serie("Ingressos", "ingressos", COLOR_INGRESSOS),
        serie("Despeses", "despeses", COLOR_DESPESES),
      ],
    },
    options: {
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      scales: {
        x: { grid: { display: false } },
        y: {
          beginAtZero: true,
          grid: { color: COLOR_GRAELLA },
          ticks: { callback: (valor) => euros(valor), maxTicksLimit: 6 },
        },
      },
      plugins: {
        tooltip: {
          callbacks: { label: (p) => ` ${p.dataset.label}: ${euros(p.raw)}` },
        },
      },
    },
  });
}

async function carregaGrafics() {
  const contenidor = document.getElementById("grafics");
  try {
    const resposta = await fetch(contenidor.dataset.url);
    if (!resposta.ok) {
      throw new Error(`Codi HTTP ${resposta.status}`);
    }
    const dades = await resposta.json();
    const canvasCategories = document.getElementById("grafic-categories");
    if (canvasCategories) {
      dibuixaCategories(canvasCategories, dades.per_categoria);
    }
    dibuixaEvolucio(document.getElementById("grafic-evolucio"), dades.evolucio);
  } catch (error) {
    console.error(error);
    document.getElementById("error-grafics").hidden = false;
  }
}

carregaGrafics();
