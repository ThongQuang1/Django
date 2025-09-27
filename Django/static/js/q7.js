// static/js/q7.js — Q7: Xác suất bán hàng theo Nhóm hàng (fetch API Django)
import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

const width = 900, height = 500, margin = {top:60, right:30, bottom:50, left:200};
const svg = d3.select("#chart-container").append("svg").attr("viewBox", `0 0 ${width} ${height}`);
const g = svg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);
const innerWidth = width - margin.left - margin.right;
const innerHeight = height - margin.top - margin.bottom;
const tooltip = d3.select("body").append("div").attr("class", "tooltip").style("opacity", 0);

fetch("/api/q7/")
  .then(res => res.json())
  .then(salesProb => {
    if (!salesProb || salesProb.length === 0) {
      g.append("text").text("Không có dữ liệu Q7").style("fill","red");
      return;
    }

    const y = d3.scaleBand()
      .domain(salesProb.map(d => d.Label_Y))
      .range([0, innerHeight])
      .padding(0.2);

    const x = d3.scaleLinear()
      .domain([0, d3.max(salesProb, d => d.XacSuat) * 1.2])
      .range([0, innerWidth]);

    const color = d3.scaleOrdinal()
      .domain(salesProb.map(d => d.Label_Y))
      .range(["#16a085","#34495e","#e74c3c","#f1c40f","#525a7c"]);

    g.selectAll("rect")
      .data(salesProb)
      .join("rect")
        .attr("y", d => y(d.Label_Y))
        .attr("x", 0)
        .attr("height", y.bandwidth())
        .attr("width", d => x(d.XacSuat))
        .attr("fill", d => color(d.Label_Y))
        .on("mousemove", (event, d) => {
          tooltip.style("opacity", 1)
            .html(`<b>${d.Label_Y}</b><br/>Số đơn hàng: ${d3.format(",")(d.SoDonHang)}<br/>Xác suất: ${(d.XacSuat*100).toFixed(1)}%`)
            .style("left", (event.pageX + 15) + "px")
            .style("top", (event.pageY - 28) + "px");
        })
        .on("mouseleave", () => tooltip.style("opacity", 0));

    const yAxis = d3.axisLeft(y);
    const xAxis = d3.axisBottom(x).tickFormat(d3.format(".0%"));

    g.append("g").call(yAxis);
    g.append("g")
      .attr("transform", `translate(0,${innerHeight})`)
      .call(xAxis);

    svg.append("text")
      .attr("x", width/2)
      .attr("y", margin.top/2)
      .attr("text-anchor", "middle")
      .style("font-size", "16px")
      .style("font-weight", "bold")
      .style("fill", "#16a085")
      .text("Xác suất bán hàng theo nhóm hàng");
  })
  .catch(err => {
    console.error("Lỗi load API Q7", err);
    g.append("text").text("Không load được dữ liệu Q7").style("fill","red");
  });
