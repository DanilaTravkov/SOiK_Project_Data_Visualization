import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

const data = {
    name: "Eve",
    children: [
        { name: "Cain" },
        { name: "Seth", children: [{ name: "Enos" }, { name: "Noam" }] },
        { name: "Abel" },
        { name: "Awan", children: [{ name: "Enoch" }] },
        { name: "Azura" },
    ],
};

const nodeSize = 50;
const root = d3.hierarchy(data).eachBefore(
    (
        (i) => (d) =>
            (d.index = i++)
    )(0),
);

const svg = d3
    .create("svg")
    .attr("width", 500)
    .attr("height", 500)
    .attr("viewBox", [-nodeSize / 2, (-nodeSize * 3) / 2, 500, 500])
    .attr(
        "style",
        "max-width: 100%; height: auto; font: 20px sans-serif; overflow: visible;",
    );

const link = svg
    .append("g")
    .attr("fill", "none")
    .attr("stroke", "#999")
    .selectAll()
    .data(root.links())
    .join("path")
    .attr(
        "d",
        (d) => `
      M${d.source.depth * nodeSize},${d.source.index * nodeSize}
      V${d.target.index * nodeSize}
      h${nodeSize}
    `,
    );

const node = svg
    .append("g")
    .selectAll()
    .data(root.descendants())
    .join("g")
    .attr("transform", (d) => `translate(0,${d.index * nodeSize})`);

node.append("circle")
    .attr("cx", (d) => d.depth * nodeSize)
    .attr("r", 5)
    .attr("fill", (d) => (d.children ? null : "#999"));

node.append("text")
    .attr("dy", "0.32em")
    .attr("x", (d) => d.depth * nodeSize + 6)
    .text((d) => d.data.name);

node.append("title").text((d) =>
    d
        .ancestors()
        .reverse()
        .map((d) => d.data.name)
        .join("/"),
);

document.body.appendChild(svg.node());
