
console.log("Fitness Tracker loaded");
document.addEventListener("DOMContentLoaded", () => {

  const weeklyCanvas = document.getElementById("weeklyProgressChart");
  const perDayCanvas = document.getElementById("caloriesPerDayChart");
  const byActCanvas  = document.getElementById("caloriesByActivityChart");

  if (!weeklyCanvas && !perDayCanvas && !byActCanvas) return;


  const d = window.statsData;
  if (!d) {
    console.warn("statsData not found. Ensure stats.html defines window.statsData.");
    return;
  }

  if (weeklyCanvas && Array.isArray(d.weeklyLabels) && d.weeklyLabels.length > 0) {
    new Chart(weeklyCanvas.getContext("2d"), {
      type: "bar",
      data: {
        labels: d.weeklyLabels,
        datasets: [{
          label: "Calories (Last 7 Days)",
          data: d.weeklyData,
          borderWidth: 2
        }]
      },
      options: {
        responsive: true,
        scales: { y: { beginAtZero: true } }
      }
    });
  }

  if (perDayCanvas && Array.isArray(d.perDayLabels) && d.perDayLabels.length > 0) {
    new Chart(perDayCanvas.getContext("2d"), {
      type: "line",
      data: {
        labels: d.perDayLabels,
        datasets: [{
          label: "Calories",
          data: d.perDayData,
          borderWidth: 2,
          fill: false
        }]
      },
      options: {
        responsive: true,
        scales: { y: { beginAtZero: true } }
      }
    });
  }

  if (byActCanvas && Array.isArray(d.activityLabels) && d.activityLabels.length > 0) {
    new Chart(byActCanvas.getContext("2d"), {
      type: "bar",
      data: {
        labels: d.activityLabels,
        datasets: [{
          label: "Calories",
          data: d.activityData,
          borderWidth: 2
        }]
      },
      options: {
        responsive: true,
        scales: { y: { beginAtZero: true } }
      }
    });
  }
});
