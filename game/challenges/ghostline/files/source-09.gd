var plan := Course.layout(level)
for i in plan.points.size(): graph.add_point(i, plan.points[i])
for i in range(0, plan.edges.size(), 2):
    graph.connect_points(plan.edges[i], plan.edges[i+1])
