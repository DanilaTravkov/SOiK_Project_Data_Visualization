import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";

// Prevent page scrolling when interacting with the graph
document.addEventListener(
    "wheel",
    (event) => {
        if (event.target.closest("#graph")) {
            event.preventDefault();
        }
    },
    { passive: false },
);

document.addEventListener("DOMContentLoaded", () => {
    const mainViewEl = document.getElementById("main-view");
    if (!mainViewEl) throw new Error("No #main-view element found");
    // Parse the graph data from JSON
    const graphData = JSON.parse(mainViewEl.dataset.graph);

    // Get container dimensions
    const container = document.getElementById("main-view");
    const containerRect = container.getBoundingClientRect();
    const containerWidth = containerRect.width;
    const containerHeight = containerRect.height;

    const svg = d3
        .select("#graph")
        .attr("width", containerWidth)
        .attr("height", containerHeight)
        .style("border", "1px solid #ccc")
        .style("background-color", "#f9f9f9")
        .style("display", "block") // Ensure display is block
        .style("overflow", "hidden"); // Prevent any overflow

    const width = containerWidth;
    const height = containerHeight;

    const g = svg.append("g");

    svg.append("defs")
        .append("marker")
        .attr("id", "arrow")
        .attr("viewBox", "0 -5 10 10")
        .attr("refX", 15)
        .attr("refY", 0)
        .attr("markerWidth", 6)
        .attr("markerHeight", 6)
        .attr("orient", "auto")
        .append("path")
        .attr("d", "M0,-5L10,0L0,5")
        .attr("fill", "#999");

    const simulation = d3
        .forceSimulation(graphData.nodes)
        .force(
            "link",
            d3
                .forceLink(graphData.edges)
                .id((d) => d.id)
                .distance(150),
        )
        .force("charge", d3.forceManyBody().strength(-400).distanceMax(800))
        .force("center", d3.forceCenter(width / 2, height / 2))
        .force("x", d3.forceX(width / 2).strength(0.05))
        .force("y", d3.forceY(height / 2).strength(0.05))
        .force("collision", d3.forceCollide().radius(40));

    // Handle window resize
    window.addEventListener("resize", () => {
        const newRect = container.getBoundingClientRect();
        const newWidth = newRect.width;
        const newHeight = newRect.height;

        svg.attr("width", newWidth).attr("height", newHeight);

        // Update force center
        simulation.force("center", d3.forceCenter(newWidth / 2, newHeight / 2));
        simulation.alpha(0.3).restart();

        // Update zoom behavior with extended bounds
        zoom.translateExtent([
            [-newWidth * 5, -newHeight * 5],
            [newWidth * 6, newHeight * 6],
        ]);

        // Reinitialize minimap with new dimensions
        setTimeout(() => {
            initializeMinimap();
        }, 100);
    });

    const link = g
        .append("g")
        .attr("class", "links")
        .selectAll("line")
        .data(graphData.edges)
        .enter()
        .append("line")
        .attr("marker-end", "url(#arrow)")
        .style("stroke", "#999")
        .style("stroke-opacity", 0.6)
        .style("stroke-width", 2);

    const dragBehavior = d3
        .drag()
        .on("start", dragstarted)
        .on("drag", dragged)
        .on("end", dragended);

    const nodeGroups = g
        .append("g")
        .attr("class", "nodes")
        .selectAll(".node")
        .data(graphData.nodes, (d) => d.id)
        .enter()
        .append("g")
        .attr("class", "node")
        .call(dragBehavior);

    nodeGroups
        .append("circle")
        .attr("r", 10)
        .style("fill", "steelblue")
        .style("stroke", "black")
        .style("stroke-width", 1);

    nodeGroups
        .append("text")
        .text((d) => d.name || d.label || d.id)
        .attr("x", 15)
        .attr("y", 4)
        .style("font-family", "sans-serif")
        .style("font-size", "12px")
        .attr("fill", "#000")
        .style("pointer-events", "none");

    // Add tooltips for additional node information
    nodeGroups.append("title").text((d) => {
        let tooltip = `ID: ${d.id}`;
        if (d.name) tooltip += `\nName: ${d.name}`;
        if (d.type) tooltip += `\nType: ${d.type}`;
        if (d.address) tooltip += `\nAddress: ${d.address}`;
        return tooltip;
    });

    const nodesById = {};
    graphData.nodes.forEach((n) => (nodesById[n.id] = n));

    // resolve source/target to node objects
    graphData.edges.forEach((edge) => {
        if (typeof edge.source === "string")
            edge.source = nodesById[edge.source];
        if (typeof edge.target === "string")
            edge.target = nodesById[edge.target];
    });

    let currentTransform = d3.zoomIdentity;

    // Minimap variables - declare early to avoid scoping issues
    let minimapReady = false;
    let minimapScale = null;

    simulation.on("tick", () => {
        link.attr("x1", (d) => d.source.x)
            .attr("y1", (d) => d.source.y)
            .attr("x2", (d) => d.target.x)
            .attr("y2", (d) => d.target.y);

        d3.selectAll(".node").attr(
            "transform",
            (d) => `translate(${d.x},${d.y})`,
        );

        if (minimapReady) updateMinimap();
    });

    function dragstarted(event, d) {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        d.fx = d.x;
        d.fy = d.y;
        // Fix other nodes temporarily to prevent chaotic movement
        simulation.alpha(0.1);
    }
    function dragged(event, d) {
        d.fx = event.x;
        d.fy = event.y;
    }
    function dragended(event, d) {
        if (!event.active) simulation.alphaTarget(0);
        // Keep the node fixed at its final position
        // This prevents the graph from completely reorganizing after drag
        // Comment out these lines if you prefer nodes to be dynamic after dragging
        // d.fx = null;
        // d.fy = null;

        // Optional: If you want nodes to stay where they are dropped but still
        // allow future dragging, keep these lines uncommented:
        d.fx = d.x;
        d.fy = d.y;
    }

    const zoom = d3
        .zoom()
        .scaleExtent([0.1, 5])
        .translateExtent([
            [-10000, -10000],
            [10000, 10000],
        ])
        .on("zoom", (event) => {
            currentTransform = event.transform;
            g.attr("transform", currentTransform);
            if (minimapReady) updateMinimap();

            // Prevent default behaviors that might cause page scrolling
            event.sourceEvent?.preventDefault();
            event.sourceEvent?.stopPropagation();
        });

    svg.call(zoom);

    // Prevent mouse wheel events from propagating to the page
    svg.on("wheel", (event) => {
        event.preventDefault();
    });

    // Set initial zoom to be more reasonable for minimap viewport
    const initialScale = 0.7;
    const initialTransform = d3.zoomIdentity
        .translate(width * 0.1, height * 0.1) // Offset slightly from center
        .scale(initialScale);
    svg.call(zoom.transform, initialTransform);

    // Add a reset zoom button to the toolbar
    d3.select("#toolbar")
        .append("button")
        .attr("id", "reset-zoom")
        .text("Reset View")
        .on("click", () => {
            svg.transition()
                .duration(750)
                .call(zoom.transform, initialTransform);
        });

    // ----------------------------
    // TREE VIEW implementation
    // ----------------------------

    // Global state to track which nodes are expanded
    let expandedNodes = new Set();

    function buildTreeStructure(nodes, edges) {
        // Create a map of nodes by ID for quick lookup
        const nodeMap = new Map();
        nodes.forEach((node) => {
            nodeMap.set(node.id, {
                ...node,
                children: [],
                parents: [],
                expanded: expandedNodes.has(node.id),
            });
        });

        // Build parent-child relationships
        edges.forEach((edge) => {
            const sourceId =
                typeof edge.source === "string" ? edge.source : edge.source.id;
            const targetId =
                typeof edge.target === "string" ? edge.target : edge.target.id;

            const sourceNode = nodeMap.get(sourceId);
            const targetNode = nodeMap.get(targetId);

            if (sourceNode && targetNode) {
                sourceNode.children.push(targetNode);
                targetNode.parents.push(sourceNode);
            }
        });

        // Find root nodes (nodes with no parents)
        const rootNodes = Array.from(nodeMap.values()).filter(
            (node) => node.parents.length === 0,
        );

        // If no root nodes, pick the first node as root
        if (rootNodes.length === 0 && nodeMap.size > 0) {
            rootNodes.push(Array.from(nodeMap.values())[0]);
        }

        return { rootNodes, nodeMap };
    }

    function createTreeView() {
        const treeContainer = d3.select("#tree-view");
        treeContainer.selectAll("*").remove(); // Clear existing content

        // Set tree container styles to ensure proper scrolling
        treeContainer
            .style("overflow-y", "auto")
            .style("height", "50vh") // Fixed height to ensure bird view is visible
            .style("display", "flex")
            .style("flex-direction", "column");

        // Add title
        treeContainer
            .append("div")
            .style("font-weight", "bold")
            .style("margin-bottom", "10px")
            .style("color", "#333")
            .style("flex-shrink", "0") // Prevent title from shrinking
            .text("Graph Structure");

        const { rootNodes, nodeMap } = buildTreeStructure(
            graphData.nodes,
            graphData.edges,
        );

        const treeList = treeContainer
            .append("div")
            .attr("class", "tree-list")
            .style("font-family", "monospace")
            .style("font-size", "12px")
            .style("overflow-y", "visible")
            .style("flex", "1 1 auto"); // Allow this element to grow and shrink

        function renderNode(node, container, depth = 0, visited = new Set()) {
            if (visited.has(node.id)) {
                // Avoid infinite loops in cyclic graphs
                return;
            }
            visited.add(node.id);

            const nodeDiv = container
                .append("div")
                .attr("class", "tree-node")
                .style("margin-left", depth * 15 + "px")
                .style("cursor", "pointer")
                .style("padding", "2px")
                .style("border-radius", "3px")
                .on("mouseover", function () {
                    d3.select(this).style("background-color", "#e6f3ff");
                    console.log(
                        "Hovering over tree node:",
                        node.id,
                        node.label,
                    );

                    // Highlight corresponding node in main graph
                    d3.selectAll(".node").style("opacity", 0.3);

                    // More specific selection with debugging
                    const matchingNodes = d3
                        .selectAll(".node")
                        .filter((d) => {
                            console.log("Comparing:", d.id, "with", node.id);
                            return String(d.id) === String(node.id);
                        })
                        .style("opacity", 1);

                    console.log("Found matching nodes:", matchingNodes.size());
                })
                .on("mouseout", function () {
                    d3.select(this).style("background-color", "transparent");
                    // Reset all nodes
                    d3.selectAll(".node").style("opacity", 1);
                })
                .on("click", function (event) {
                    event.stopPropagation(); // Prevent event bubbling
                    console.log("Tree node clicked:", node.id, node.label);

                    // Focus on node in main graph
                    const graphNode = graphData.nodes.find(
                        (n) => String(n.id) === String(node.id),
                    );

                    console.log("Found graph node:", graphNode);
                    console.log(
                        "Zooming to node:",
                        node.id,
                        "at position:",
                        graphNode
                            ? `${graphNode.x}, ${graphNode.y}`
                            : "not found",
                    );

                    if (
                        graphNode &&
                        graphNode.x !== undefined &&
                        graphNode.y !== undefined
                    ) {
                        // Reset all node highlighting first
                        d3.selectAll(".node").style("opacity", 1);

                        // Get current SVG dimensions
                        const currentWidth = +svg.attr("width");
                        const currentHeight = +svg.attr("height");

                        const scale = 1.5;
                        const translate = [
                            currentWidth / 2 - scale * graphNode.x,
                            currentHeight / 2 - scale * graphNode.y,
                        ];
                        const transform = d3.zoomIdentity
                            .translate(translate[0], translate[1])
                            .scale(scale);

                        // Zoom to the node and then highlight it
                        svg.transition()
                            .duration(750)
                            .call(zoom.transform, transform)
                            .on("end", function () {
                                // After zoom completes, highlight the target node
                                d3.selectAll(".node").style("opacity", 0.3);
                                d3.selectAll(".node")
                                    .filter(
                                        (d) => String(d.id) === String(node.id),
                                    )
                                    .style("opacity", 1);

                                // Reset highlighting after 2 seconds
                                setTimeout(() => {
                                    d3.selectAll(".node").style("opacity", 1);
                                }, 2000);
                            });
                    }
                });

            const hasChildren = node.children.length > 0;

            const nodeContent = nodeDiv
                .append("div")
                .style("display", "flex")
                .style("align-items", "center");

            if (hasChildren) {
                nodeContent
                    .append("span")
                    .attr("class", "tree-toggle")
                    .style("margin-right", "5px")
                    .style("cursor", "pointer")
                    .style("user-select", "none")
                    .text(node.expanded ? "▼" : "▶")
                    .on("click", function (event) {
                        event.stopPropagation();
                        console.log("Toggle clicked for node:", node.id);
                        if (expandedNodes.has(node.id)) {
                            expandedNodes.delete(node.id);
                        } else {
                            expandedNodes.add(node.id);
                        }
                        createTreeView(); // Re-render tree
                    });
            } else {
                nodeContent
                    .append("span")
                    .style("margin-right", "5px")
                    .style("width", "10px")
                    .text("•");
            }

            nodeContent
                .append("span")
                .attr("class", "node-label")
                .style("color", "#0066cc")
                .style("pointer-events", "none")
                .text(node.name || node.label || node.id);

            // Add type indicator if available
            if (node.type) {
                nodeContent
                    .append("span")
                    .style("margin-left", "8px")
                    .style("color", "#888")
                    .style("font-size", "9px")
                    .style("background", "#f0f0f0")
                    .style("padding", "1px 4px")
                    .style("border-radius", "3px")
                    .text(`[${node.type}]`);
            }

            nodeContent
                .append("span")
                .style("margin-left", "5px")
                .style("color", "#666")
                .style("font-size", "10px")
                .text(`(${node.children.length} children)`);

            // Render children if expanded
            if (node.expanded && hasChildren) {
                const childrenContainer = nodeDiv
                    .append("div")
                    .attr("class", "tree-children");

                // Sort children for better organization (optional)
                const sortedChildren = [...node.children].sort((a, b) => {
                    return (a.name || a.label || a.id).localeCompare(
                        b.name || b.label || b.id,
                    );
                });

                sortedChildren.forEach((child) => {
                    renderNode(
                        child,
                        childrenContainer,
                        depth + 1,
                        new Set(visited),
                    );
                });
            }
        }

        // Render root nodes
        // Sort root nodes for consistency
        const sortedRoots = [...rootNodes].sort((a, b) => {
            return (a.name || a.label || a.id).localeCompare(
                b.name || b.label || b.id,
            );
        });

        sortedRoots.forEach((rootNode) => {
            renderNode(rootNode, treeList, 0);
        });

        // Show orphaned nodes (nodes that couldn't be reached from roots)
        const renderedNodes = new Set();
        function collectAllReachableNodes(nodes) {
            nodes.forEach((node) => {
                if (!renderedNodes.has(node.id)) {
                    renderedNodes.add(node.id);
                    // Always traverse children, regardless of expanded state
                    collectAllReachableNodes(node.children);
                }
            });
        }
        collectAllReachableNodes(rootNodes);

        const orphanedNodes = Array.from(nodeMap.values()).filter(
            (node) => !renderedNodes.has(node.id),
        );
        if (orphanedNodes.length > 0) {
            treeList
                .append("div")
                .style("margin-top", "10px")
                .style("color", "#666")
                .style("font-size", "11px")
                .text("Disconnected nodes:");

            // Sort orphaned nodes for better readability
            const sortedOrphans = [...orphanedNodes].sort((a, b) => {
                return (a.name || a.label || a.id).localeCompare(
                    b.name || b.label || b.id,
                );
            });

            sortedOrphans.forEach((node) => {
                renderNode(node, treeList, 0);
            });
        }

        // Force browser to recognize the need for scrollbars
        setTimeout(() => {
            treeContainer.node().scrollTop = 0;

            // Ensure tree view doesn't overflow and push bird view out of sight
            const sidebarHeight =
                document.querySelector(".sidebar").offsetHeight;
            const birdViewHeight =
                document.getElementById("bird-view").offsetHeight;
            const maxTreeHeight = sidebarHeight - birdViewHeight - 20; // 20px buffer

            // Update height if needed
            if (treeContainer.node().offsetHeight > maxTreeHeight) {
                treeContainer.style("max-height", maxTreeHeight + "px");
            }
        }, 0);
    }

    // Initialize tree view
    createTreeView();

    // ----------------------------
    // MINIMAP implementation
    // ----------------------------
    const minimapSvg = d3
        .select("#minimap")
        .attr("width", 220)
        .attr("height", 240)
        .style("border", "1px solid #ccc")
        .style("background", "#fff");

    const minimapWidth = 220;
    const minimapHeight = 180; // Reduced height to fit in the bird-view

    // Add title
    minimapSvg
        .append("text")
        .attr("x", minimapWidth / 2)
        .attr("y", 15)
        .attr("text-anchor", "middle")
        .style("font-family", "sans-serif")
        .style("font-size", "12px")
        .style("font-weight", "bold")
        .style("fill", "#333")
        .text("Overview");

    // Create minimap groups with offset for title
    const minimapEdgesG = minimapSvg
        .append("g")
        .attr("class", "minimap-edges")
        .attr("transform", "translate(0, 20)");
    const minimapNodesG = minimapSvg
        .append("g")
        .attr("class", "minimap-nodes")
        .attr("transform", "translate(0, 20)");

    // Viewport rectangle to show current view
    const viewportRect = minimapSvg
        .append("rect")
        .attr("class", "viewport")
        .attr("fill", "none")
        .attr("stroke", "red")
        .attr("stroke-width", 2)
        .attr("opacity", 0.7)
        .attr("transform", "translate(0, 20)");

    function initializeMinimap() {
        // Wait for simulation to position nodes
        if (
            graphData.nodes.some((n) => n.x === undefined || n.y === undefined)
        ) {
            setTimeout(initializeMinimap, 50);
            return;
        }

        // Calculate bounds of all nodes with extra safety margin
        const xExtent = d3.extent(graphData.nodes, (d) => d.x);
        const yExtent = d3.extent(graphData.nodes, (d) => d.y);

        // Add much more generous padding to give viewport room to move
        const xRange = xExtent[1] - xExtent[0];
        const yRange = yExtent[1] - yExtent[0];
        const xPadding = Math.max(xRange * 1.5, 200); // 150% padding for viewport movement
        const yPadding = Math.max(yRange * 1.5, 200);

        // Calculate the padded bounds
        const xMin = xExtent[0] - xPadding;
        const xMax = xExtent[1] + xPadding;
        const yMin = yExtent[0] - yPadding;
        const yMax = yExtent[1] + yPadding;

        const totalXRange = xMax - xMin;
        const totalYRange = yMax - yMin;

        // Create scale that fits the entire graph with proper aspect ratio
        const graphAspectRatio = totalXRange / totalYRange;
        const minimapAspectRatio = minimapWidth / minimapHeight;

        let scaleWidth, scaleHeight, offsetX, offsetY;
        const margin = 10; // Margin from minimap edges

        if (graphAspectRatio > minimapAspectRatio) {
            // Graph is wider relative to minimap, fit to width
            scaleWidth = minimapWidth - 2 * margin;
            scaleHeight = scaleWidth / graphAspectRatio;
            offsetX = margin;
            offsetY = (minimapHeight - scaleHeight) / 2;
        } else {
            // Graph is taller relative to minimap, fit to height
            scaleHeight = minimapHeight - 2 * margin;
            scaleWidth = scaleHeight * graphAspectRatio;
            offsetX = (minimapWidth - scaleWidth) / 2;
            offsetY = margin;
        }

        minimapScale = {
            x: d3
                .scaleLinear()
                .domain([xMin, xMax])
                .range([offsetX, offsetX + scaleWidth]),
            y: d3
                .scaleLinear()
                .domain([yMin, yMax])
                .range([offsetY, offsetY + scaleHeight]),
        };

        // Create minimap nodes
        minimapNodesG
            .selectAll("circle")
            .data(graphData.nodes)
            .enter()
            .append("circle")
            .attr("r", 2)
            .attr("fill", "steelblue")
            .attr("stroke", "white")
            .attr("stroke-width", 0.5);

        // Create minimap edges
        minimapEdgesG
            .selectAll("line")
            .data(graphData.edges)
            .enter()
            .append("line")
            .attr("stroke", "#999")
            .attr("stroke-width", 0.5)
            .attr("opacity", 0.8)
            .append("title")
            .text((d) => {
                let tooltip = `Route: ${d.source} → ${d.target}`;
                if (d.distance_km) tooltip += `\nDistance: ${d.distance_km} km`;
                if (d.travel_time_min)
                    tooltip += `\nTravel time: ${d.travel_time_min} min`;
                return tooltip;
            });

        updateMinimap();
        console.log("Minimap initialized successfully");
    }

    function updateMinimap() {
        if (!minimapReady || !minimapScale) return;

        // Update node positions
        minimapNodesG
            .selectAll("circle")
            .attr("cx", (d) => minimapScale.x(d.x))
            .attr("cy", (d) => minimapScale.y(d.y));

        // Update edge positions
        minimapEdgesG
            .selectAll("line")
            .attr("x1", (d) => minimapScale.x(d.source.x))
            .attr("y1", (d) => minimapScale.y(d.source.y))
            .attr("x2", (d) => minimapScale.x(d.target.x))
            .attr("y2", (d) => minimapScale.y(d.target.y));

        // Update viewport rectangle
        const transform = currentTransform;

        // Get current SVG dimensions
        const currentWidth = +svg.attr("width");
        const currentHeight = +svg.attr("height");

        // Calculate what area of the main graph is currently visible
        const visibleX0 = transform.invertX(0);
        const visibleY0 = transform.invertY(0);
        const visibleX1 = transform.invertX(currentWidth);
        const visibleY1 = transform.invertY(currentHeight);

        // Convert to minimap coordinates
        const minimapX0 = minimapScale.x(visibleX0);
        const minimapY0 = minimapScale.y(visibleY0);
        const minimapX1 = minimapScale.x(visibleX1);
        const minimapY1 = minimapScale.y(visibleY1);

        // Calculate viewport rectangle with clamping
        const rectX = Math.min(minimapX0, minimapX1);
        const rectY = Math.min(minimapY0, minimapY1);
        const rectWidth = Math.abs(minimapX1 - minimapX0);
        const rectHeight = Math.abs(minimapY1 - minimapY0);

        // Clamp to minimap boundaries
        const clampedX = Math.max(0, Math.min(rectX, minimapWidth));
        const clampedY = Math.max(0, Math.min(rectY, minimapHeight));
        const clampedWidth = Math.min(rectWidth, minimapWidth - clampedX);
        const clampedHeight = Math.min(rectHeight, minimapHeight - clampedY);

        viewportRect
            .attr("x", clampedX)
            .attr("y", clampedY)
            .attr("width", Math.max(0, clampedWidth))
            .attr("height", Math.max(0, clampedHeight));
    }

    // Add click navigation on minimap
    minimapSvg.on("click", (event) => {
        if (!minimapScale) return;

        const [mx, my] = d3.pointer(event);
        // Adjust for title offset
        const adjustedMy = my - 20;

        const graphX = minimapScale.x.invert(mx);
        const graphY = minimapScale.y.invert(adjustedMy);

        const k = currentTransform.k;
        const tx = width / 2 - k * graphX;
        const ty = height / 2 - k * graphY;
        const newTransform = d3.zoomIdentity.translate(tx, ty).scale(k);

        // Use a smooth transition and prevent default behavior
        svg.transition().duration(450).call(zoom.transform, newTransform);

        // Prevent event propagation to avoid unwanted page scrolling
        event.preventDefault();
        event.stopPropagation();
    });

    // Make sure the bird view is always visible
    const ensureBirdViewVisibility = () => {
        const birdView = document.getElementById("bird-view");
        if (birdView) {
            // Ensure the bird view is visible by keeping it in a fixed position
            birdView.style.position = "sticky";
            birdView.style.bottom = "0";
        }
    };

    // Initialize minimap after a delay
    setTimeout(() => {
        initializeMinimap();
        minimapReady = true;
        ensureBirdViewVisibility();
    }, 100);

    console.log(
        "Main graph initialized successfully - with tree view and minimap",
    );
});
