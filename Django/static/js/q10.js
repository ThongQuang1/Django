// static/js/q10.js — Q10: Xác suất mua theo tháng của mặt hàng theo nhóm hàng
import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

const width = 900, height = 600, margin = {top:60, right:30, bottom:40, left:60};
const svg = d3.select("#chart-container")
  .append("svg")
  .attr("viewBox", `0 0 ${width} ${height}`)
  .append("g")
  .attr("transform", `translate(${margin.left},${margin.top})`);

const innerWidth = width - margin.left - margin.right;
const innerHeight = height - margin.top - margin.bottom;

const tooltip = d3.select("body").append("div").attr("class", "tooltip").style("opacity", 0);

fetch("/api/q10/")
  .then(res => res.json())
  .then(data => {
    if (!data || data.length === 0) {
      svg.append("text").text("Không có dữ liệu Q10").style("fill","red");
      return;
    }

    const groups = Array.from(new Set(data.map(d => d.NhomHang)));
    const numCols = 3;
    const numRows = Math.ceil(groups.length / numCols);
    const cellWidth = innerWidth / numCols;
    const cellHeight = innerHeight / numRows;
    const color = d3.scaleOrdinal(d3.schemeTableau10);

    groups.forEach((group, i) => {
      const row = Math.floor(i / numCols);
      const col = i % numCols;
      const x0 = col * cellWidth;
      const y0 = row * cellHeight;

      const g = svg.append("g").attr("transform", `translate(${x0},${y0})`);
      const groupData = data.filter(d => d.NhomHang === group);

      const items = Array.from(new Set(groupData.map(d => d.MaHang)));
      const chartWidth = cellWidth - 60;
      const chartHeight = cellHeight - 60;

      const monthsExtent = d3.extent(groupData, d => d.Thang);
      if (monthsExtent[0] == null) monthsExtent[0] = 1;
      if (monthsExtent[1] == null) monthsExtent[1] = 12;
      if (monthsExtent[0] === monthsExtent[1]) {
        monthsExtent[0] -= 0.5;
        monthsExtent[1] += 0.5;
      }

      const x = d3.scaleLinear()
        .domain(monthsExtent)
        .range([0, chartWidth]);

      const maxProb = d3.max(groupData, d => d.XacSuat) || 0.01;
      const y = d3.scaleLinear()
        .domain([0, Math.min(1, maxProb * 1.1)])
        .nice()
        .range([chartHeight, 0]);

      const chartArea = g.append("g").attr("transform", `translate(50,20)`);

      items.forEach(item => {
        const itemData = groupData.filter(d => d.MaHang === item);
        const line = d3.line()
          .x(d => x(d.Thang))
          .y(d => y(d.XacSuat));

        chartArea.append("path")
          .datum(itemData)
          .attr("fill", "none")
          .attr("stroke", color(item))
          .attr("stroke-width", 2)
          .attr("d", line);

        chartArea.selectAll(null)
          .data(itemData)
          .join("circle")
          .attr("cx", d => x(d.Thang))
          .attr("cy", d => y(d.XacSuat))
          .attr("r", 2)
          .attr("fill", color(item))
          .on("mousemove", (event, d) => {
            tooltip.style("opacity", 1)
              .html(`<b>${d.TenHang}</b><br/>Tháng: T${d.Thang}<br/>Xác suất: ${(d.XacSuat*100).toFixed(1)}%`)
              .style("left", (event.pageX + 15) + "px")
              .style("top", (event.pageY - 28) + "px");
          })
          .on("mouseleave", () => tooltip.style("opacity", 0));
      });

      chartArea.append("g")
        .attr("transform", `translate(0,${chartHeight})`)
        .call(d3.axisBottom(x).ticks(6).tickFormat(d => `T${String(Math.round(d)).padStart(2,'0')}`));

      chartArea.append("g")
        .call(d3.axisLeft(y).ticks(4).tickFormat(d3.format(".0%")));

      g.append("text")
        .attr("x", cellWidth / 2)
        .attr("y", 10)
        .attr("text-anchor", "middle")
        .style("font-size", "12px")
        .style("font-weight", "bold")
        .text(`[${group}]`);
    });

    svg.append("text")
      .attr("x", innerWidth/2)
      .attr("y", -20)
      .attr("text-anchor", "middle")
      .style("font-size", "16px")
      .style("font-weight", "bold")
      .text("Xác suất bán hàng của mặt hàng theo nhóm hàng trong từng tháng");
  })
  .catch(err => {
    console.error("Lỗi load API Q10", err);
    svg.append("text").text("Không load được dữ liệu Q10").style("fill","red");
  });
