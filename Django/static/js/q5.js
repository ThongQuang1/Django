// static/js/q5.js — Q5: Doanh số trung bình theo Ngày trong tháng (fetch API Django)
import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

const width = 950, height = 500, margin = {top:60, right:30, bottom:100, left:80};
const svg = d3.select("#chart-container").append("svg").attr("viewBox", `0 0 ${width} ${height}`);
const g = svg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);
const innerWidth = width - margin.left - margin.right;
const innerHeight = height - margin.top - margin.bottom;
const tooltip = d3.select("body").append("div").attr("class", "tooltip").style("opacity", 0);

fetch("/api/q5/")
  .then(res => res.json())
  .then(daily => {
    if (!daily || daily.length === 0) {
      g.append("text").text("Không có dữ liệu Q5").style("fill","red");
      return;
    }

    // Tìm best & worst
    const best = d3.max(daily, d => d.Doanhthu_TB);
    const worst = d3.min(daily, d => d.Doanhthu_TB);

    const x = d3.scaleBand()
      .domain(daily.map(d => d.Ngay_Label))
      .range([0, innerWidth])
      .padding(0.2);

    const y = d3.scaleLinear()
      .domain([0, d3.max(daily, d => d.Doanhthu_TB)]).nice()
      .range([innerHeight, 0]);

    const color = d3.scaleOrdinal(d3.schemeTableau10).domain(daily.map(d => d.Ngay_Label));

    g.selectAll("rect")
      .data(daily)
      .join("rect")
        .attr("x", d => x(d.Ngay_Label))
        .attr("y", d => y(d.Doanhthu_TB))
        .attr("width", x.bandwidth())
        .attr("height", d => innerHeight - y(d.Doanhthu_TB))
        .attr("fill", d =>
          d.Doanhthu_TB === best ? "#2ca02c" :    // xanh lá = best
          d.Doanhthu_TB === worst ? "#d62728" :  // đỏ = worst
          color(d.Ngay_Label)
        )
        .on("mousemove", (event, d) => {
          tooltip.style("opacity", 1)
            .html(`<b>${d.Ngay_Label}</b><br/>Doanh thu TB: ${d3.format(",.0f")(d.Doanhthu_TB)} VNĐ<br/>SL TB: ${d3.format(",.0f")(d.SL_TB)}`)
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
      .text("Doanh số bán hàng trung bình theo ngày trong tháng");
  })
  .catch(err => {
    console.error("Lỗi load API Q5", err);
    g.append("text").text("Không load được dữ liệu Q5").style("fill","red");
  });
