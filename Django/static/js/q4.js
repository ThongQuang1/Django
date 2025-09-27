// static/js/q4.js — Q4: Doanh thu trung bình theo Ngày trong tuần (fetch API Django)
import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

const width = 850, height = 450, margin = {top:60, right:30, bottom:60, left:80};
const svg = d3.select("#chart-container").append("svg").attr("viewBox", `0 0 ${width} ${height}`);
const g = svg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);
const innerWidth = width - margin.left - margin.right;
const innerHeight = height - margin.top - margin.bottom;
const tooltip = d3.select("body").append("div").attr("class", "tooltip").style("opacity", 0);

fetch("/api/q4/")
  .then(res => res.json())
  .then(weekly => {
    if (!weekly || weekly.length === 0) {
      g.append("text").text("Không có dữ liệu Q4").style("fill","red");
      return;
    }

    const x = d3.scaleBand().domain(weekly.map(d => d.Ngay_Label)).range([0, innerWidth]).padding(0.2);
    const y = d3.scaleLinear().domain([0, d3.max(weekly, d => d.Doanhthu_TB)]).nice().range([innerHeight, 0]);
    const color = d3.scaleOrdinal(d3.schemeTableau10).domain(weekly.map(d => d.Ngay_Label));

    g.selectAll("rect")
      .data(weekly)
      .join("rect")
        .attr("x", d => x(d.Ngay_Label))
        .attr("y", d => y(d.Doanhthu_TB))
        .attr("width", x.bandwidth())
        .attr("height", d => innerHeight - y(d.Doanhthu_TB))
        .attr("fill", d => color(d.Ngay_Label))
        .on("mousemove", (event, d) => {
          tooltip.style("opacity", 1)
            .html(`<b>${d.Ngay_Label}</b><br/>Doanh thu TB: ${d3.format(",.0f")(d.Doanhthu_TB)} VNĐ<br/>SL TB: ${d3.format(",.0f")(d.SL_TB)}`)
            .style("left", (event.pageX + 15) + "px")
            .style("top", (event.pageY - 28) + "px");
        })
        .on("mouseleave", () => tooltip.style("opacity", 0));

    const xAxis = d3.axisBottom(x);
    const yAxis = d3.axisLeft(y).ticks(6).tickFormat(d => (d/1e6) + "M");

    g.append("g").attr("transform", `translate(0,${innerHeight})`).call(xAxis);
    g.append("g").call(yAxis);

    svg.append("text")
      .attr("x", width/2)
      .attr("y", margin.top/2)
      .attr("text-anchor", "middle")
      .style("font-size", "16px")
      .style("font-weight", "bold")
      .text("Doanh số bán hàng trung bình theo ngày trong tuần");
  })
  .catch(err => {
    console.error("Lỗi load API Q4", err);
    g.append("text").text("Không load được dữ liệu Q4").style("fill","red");
  });
