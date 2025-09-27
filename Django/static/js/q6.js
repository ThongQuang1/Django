// static/js/q6.js — Q6: Doanh số bán hàng theo Khung giờ (fetch API Django)
import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

const width = 950, height = 500, margin = {top:60, right:30, bottom:100, left:80};
const svg = d3.select("#chart-container").append("svg").attr("viewBox", `0 0 ${width} ${height}`);
const g = svg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);
const innerWidth = width - margin.left - margin.right;
const innerHeight = height - margin.top - margin.bottom;
const tooltip = d3.select("body").append("div").attr("class", "tooltip").style("opacity", 0);

fetch("/api/q6/")
  .then(res => res.json())
  .then(hourly => {
    if (!hourly || hourly.length === 0) {
      g.append("text").text("Không có dữ liệu Q6").style("fill","red");
      return;
    }

    const x = d3.scaleBand()
      .domain(hourly.map(d => d.Khung_gio))
      .range([0, innerWidth])
      .padding(0.2);

    const y = d3.scaleLinear()
      .domain([0, d3.max(hourly, d => d.Doanhthu_TB)]).nice()
      .range([innerHeight, 0]);

    const color = d3.scaleOrdinal(d3.schemeTableau10).domain(hourly.map(d => d.Khung_gio));

    g.selectAll("rect")
      .data(hourly)
      .join("rect")
        .attr("x", d => x(d.Khung_gio))
        .attr("y", d => y(d.Doanhthu_TB))
        .attr("width", x.bandwidth())
        .attr("height", d => innerHeight - y(d.Doanhthu_TB))
        .attr("fill", d => color(d.Khung_gio))
        .on("mousemove", (event, d) => {
          tooltip.style("opacity", 1)
            .html(`<b>${d.Khung_gio}</b><br/>Doanh thu TB: ${d3.format(",.0f")(d.Doanhthu_TB)} VNĐ<br/>SL TB: ${d3.format(",.0f")(d.SL_TB)}`)
            .style("left", (event.pageX + 15) + "px")
            .style("top", (event.pageY - 28) + "px");
        })
        .on("mouseleave", () => tooltip.style("opacity", 0));

    const xAxis = d3.axisBottom(x);
    const yAxis = d3.axisLeft(y).ticks(6).tickFormat(d => (d/1e6) + "M");

    g.append("g")
      .attr("transform", `translate(0,${innerHeight})`)
      .call(xAxis)
      .selectAll("text")
        .attr("transform", "rotate(45)")
        .style("text-anchor", "start");

    g.append("g").call(yAxis);

    svg.append("text")
      .attr("x", width/2)
      .attr("y", margin.top/2)
      .attr("text-anchor", "middle")
      .style("font-size", "16px")
      .style("font-weight", "bold")
      .text("Doanh số bán hàng theo khung giờ");
  })
  .catch(err => {
    console.error("Lỗi load API Q6", err);
    g.append("text").text("Không load được dữ liệu Q6").style("fill","red");
  });
