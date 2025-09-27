// static/js/q12.js — Q12: Phân phối mức chi trả của khách hàng
import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

const container = d3.select("#chart-container");
container.html("");

const width = container.node().clientWidth || 900;
const height = (window.innerHeight || 800) - 100;
const margin = { top: 60, right: 40, bottom: 60, left: 80 };

const svg = container.append("svg")
  .attr("width", "100%")
  .attr("height", height);

const g = svg.append("g")
  .attr("transform", `translate(${margin.left},${margin.top})`);

const innerWidth = width - margin.left - margin.right;
const innerHeight = height - margin.top - margin.bottom;

function formatTicks(value) {
  if (value >= 1e6) return (value/1e6).toFixed(1).replace(/\.0$/, "") + "M";
  if (value >= 1e3) return (value/1e3).toFixed(1).replace(/\.0$/, "") + "K";
  return value;
}

fetch("/api/q12/")
  .then(res => res.json())
  .then(data => {
    if (!data || data.length === 0) {
      svg.append("text").text("Không có dữ liệu Q12").style("fill","red");
      return;
    }

    const values = data.map(d => d.MucChiTra);

    const binsData = d3.bin()
      .thresholds(50)(values);

    const x = d3.scaleLinear()
      .domain([0, d3.max(values)]).nice()
      .range([0, innerWidth]);

    const y = d3.scaleLinear()
      .domain([0, d3.max(binsData, d => d.length)]).nice()
      .range([innerHeight, 0]);

    g.selectAll("rect")
      .data(binsData)
      .join("rect")
      .attr("x", d => x(d.x0))
      .attr("y", d => y(d.length))
      .attr("width", d => Math.max(0, x(d.x1) - x(d.x0) - 1))
      .attr("height", d => y(0) - y(d.length))
      .attr("fill", "#1f77b4")
      .attr("opacity", 0.6)
      .attr("stroke", "black")
      .attr("stroke-width", 0.5);

    g.append("g")
      .attr("transform", `translate(0,${innerHeight})`)
      .call(d3.axisBottom(x).ticks(8).tickFormat(formatTicks));

    g.append("g")
      .call(d3.axisLeft(y).ticks(6).tickFormat(d3.format("d")));

    svg.append("text")
      .attr("x", width / 2)
      .attr("y", margin.top / 2)
      .attr("text-anchor", "middle")
      .style("font-size", "18px")
      .style("font-weight", "bold")
      .text("Phân phối mức chi trả của khách hàng");
  })
  .catch(err => {
    console.error("Lỗi load API Q12", err);
    svg.append("text").text("Không load được dữ liệu Q12").style("fill","red");
  });
