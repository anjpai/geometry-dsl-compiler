from runtime import Runtime
rt = Runtime()
t1 = 25.0
t2 = rt.create_circle(t1)
c = t2
t3 = 50.0
t4 = 50.0
rt.move(c, t3, t4)
t5 = None
rt.render("circle.png")