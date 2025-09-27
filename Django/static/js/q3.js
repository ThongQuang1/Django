// static/js/q3.js — Q3: Doanh số bán hàng theo Tháng (fetch API Django)
import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

const width = 900, height = 500, margin = {top:50, right:30, bottom:60, left:70};
const svg = d3.select("#chart-container").append("svg").attr("viewBox", `0 0 ${width} ${height}`);
const g = svg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);
const innerWidth = width - margin.left - margin.right;
const innerHeight = height - margin.top - margin.bottom;
const tooltip = d3.select("body").append("div").attr("class", "tooltip").style("opacity", 0);

fetch("/api/q3/")
  .then(res => res.json())
  .then(sales => {
    if (!sales || sales.length === 0) {
      g.append("text").text("Không có dữ liệu Q3").style("fill","red");
      return;
    }

    // Thứ tự T01..T12..Khac
    const order = Array.from({length:12}, (_,i) => `T${String(i+1).padStart(2,"0")}`);
    order.push("Khac");
    sales.sort((a,b) => order.indexOf(a.Thang) - order.indexOf(b.Thang));

    const x = d3.scaleBand().domain(sales.map(d => d.Thang)).range([0, innerWidth]).padding(0.2);
    const y = d3.scaleLinear().domain([0, d3.max(sales, d => d.doanhthuM)]).nice().range([innerHeight, 0]);
    const color = d3.scaleOrdinal(d3.schemeTableau10).domain(sales.map(d => d.Thang));

    g.selectAll("rect")
      .data(sales)
      .join("rect")
        .attr("x", d => x(d.Thang))
        .attr("y", d => y(d.doanhthuM))
        .attr("width", x.bandwidth())
        .attr("height", d => innerHeight - y(d.doanhthuM))
        .attr("fill", d => color(d.Thang))
        .on("mousemove", (event, d) => {
          tooltip.style("opacity", 1)
            .html(`<b>${d.Thang}</b><br/>Doanh thu: ${d3.format(",.0f")(d.doanhthu)} VNĐ<br/>Số lượng: ${d.sl}`)
            .style("left", (event.pageX + 15) + "px")
            .style("top", (event.pageY - 28) + "px");
        })
        .on("mouseleave", () => tooltip.style("opacity", 0));

    const xAxis = d3.axisBottom(x);
    const yAxis = d3.axisLeft(y).ticks(6).tickFormat(d => d + "M");

    g.append("g").attr("transform", `translate(0,${innerHeight})`).call(xAxis);
    g.append("g").call(yAxis);

    svg.append("text")
      .attr("x", width/2)
      .attr("y", margin.top/2)
      .attr("text-anchor", "middle")
      .style("font-size", "16px")
      .style("font-weight", "bold")
      .text("Doanh số bán hàng theo Tháng (Triệu VNĐ)");
  })
  .catch(err => {
    console.error("Lỗi load API Q3", err);
    g.append("text").text("Không load được dữ liệu Q3").style("fill","red");
  });
