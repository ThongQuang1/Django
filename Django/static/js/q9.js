// static/js/q9.js — Q9: Xác suất bán hàng của mặt hàng theo nhóm hàng
import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

// Hàm tiện ích để wrap text
function wrap(text, width) {
  text.each(function () {
    let textSel = d3.select(this),
      words = textSel.text().split(/\s+/).reverse(),
      word,
      line = [],
      lineNumber = 0,
      lineHeight = 1.1,
      y = textSel.attr("y"),
      dy = parseFloat(textSel.attr("dy")) || 0,
      tspan = textSel.text(null).append("tspan").attr("x", 0).attr("y", y).attr("dy", dy + "em");

    while ((word = words.pop())) {
      line.push(word);
      tspan.text(line.join(" "));
      if (tspan.node().getComputedTextLength() > width) {
        line.pop();
        tspan.text(line.join(" "));
        line = [word];
        tspan = textSel.append("tspan")
          .attr("x", 0)
          .attr("y", y)
          .attr("dy", ++lineNumber * lineHeight + dy + "em")
          .text(word);
      }
    }
  });
}

// Container
const container = d3.select("#chart-container");
container.html("");

const width = container.node().clientWidth;
const height = window.innerHeight - 100;
const margin = { top: 60, right: 20, bottom: 40, left: 20 };

const svg = container.append("svg")
  .attr("width", "100%")
  .attr("height", height)
  .append("g")
  .attr("transform", `translate(${margin.left},${margin.top})`);

fetch("/api/q9/")
  .then(res => res.json())
  .then(resp => {
    const dfItemProb = resp.Data;
    const groups = Array.from(new Set(dfItemProb.map(d => d.NhomHang)));

    // Grid layout
    const numCols = 3;
    const numRows = Math.ceil(groups.length / numCols);
    const cellWidth = (width - margin.left - margin.right) / numCols;
    const cellHeight = (height - margin.top - margin.bottom) / numRows;
    const cellMargin = { top: 40, right: 40, bottom: 40, left: 180 };

    const color = d3.scaleOrdinal(d3.schemeTableau10);

    groups.forEach((group, i) => {
      const row = Math.floor(i / numCols);
      const col = i % numCols;
      const x0 = col * cellWidth;
      const y0 = row * cellHeight;

      const g = svg.append("g").attr("transform", `translate(${x0},${y0})`);

      const groupData = dfItemProb.filter(d => d.NhomHang === group)
        .sort((a, b) => d3.descending(a.XacSuat, b.XacSuat));

      const chartWidth = cellWidth - cellMargin.left - cellMargin.right;
      const chartHeight = cellHeight - cellMargin.top - cellMargin.bottom;

      const x = d3.scaleLinear()
        .domain([0, d3.max(groupData, d => d.XacSuat)])
        .range([0, chartWidth]);

      const y = d3.scaleBand()
        .domain(groupData.map(d => d.MatHang))
        .range([0, chartHeight])
        .padding(0.2);

      const chartArea = g.append("g")
        .attr("transform", `translate(${cellMargin.left}, ${cellMargin.top})`);

      // Bars
      chartArea.selectAll("rect")
        .data(groupData)
        .join("rect")
        .attr("x", 0)
        .attr("y", d => y(d.MatHang))
        .attr("width", d => x(d.XacSuat))
        .attr("height", y.bandwidth())
        .attr("fill", d => color(d.MatHang));

      // Value labels
      chartArea.selectAll("text.value")
        .data(groupData)
        .join("text")
        .attr("class", "value")
        .attr("x", d => x(d.XacSuat) + 5)
        .attr("y", d => y(d.MatHang) + y.bandwidth() / 2)
        .attr("dy", "0.35em")
        .style("font-size", "10px")
        .text(d => (d.XacSuat * 100).toFixed(2) + "%");

      // Y-axis (item names, wrapped)
      g.append("g")
        .attr("transform", `translate(${cellMargin.left}, ${cellMargin.top})`)
        .call(d3.axisLeft(y).tickSize(0))
        .selectAll(".tick text")
          .style("font-size", "10px")
          .call(wrap, cellMargin.left - 10);

      // X-axis (%)
      chartArea.append("g")
        .attr("transform", `translate(0, ${chartHeight})`)
        .call(d3.axisBottom(x).ticks(4).tickFormat(d3.format(".0%")))
        .selectAll("text")
        .style("font-size", "10px");

      // Group title
      g.append("text")
        .attr("x", cellMargin.left + chartWidth / 2)
        .attr("y", cellMargin.top - 15)
        .attr("text-anchor", "middle")
        .style("font-size", "12px")
        .style("font-weight", "bold")
        .text(`[${group}] ${groupData[0].TenNhom || group}`);
    });

    // Overall title
    svg.append("text")
      .attr("x", (width - margin.left - margin.right) / 2)
      .attr("y", -margin.top / 2)
      .attr("text-anchor", "middle")
      .style("font-size", "18px")
      .style("font-weight", "bold")
      .text("Xác suất bán hàng của mặt hàng theo nhóm hàng");
  })
  .catch(err => {
    console.error("Lỗi load API Q9", err);
    svg.append("text").text("Không load được dữ liệu Q9").style("fill","red");
  });
