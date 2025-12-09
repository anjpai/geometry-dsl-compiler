from runtime import Runtime
rt = Runtime()
# function make_grid start  (not fully lowered)
t3 = 0.0
i = t3
# label LBLt1
t4 = 5.0
t5 = 1.0 if i < t4 else 0.0
if not t5: pass  # jz to LBLt2 (lowering placeholder)
t8 = 0.0
j = t8
# label LBLt6
t9 = 5.0
t10 = 1.0 if j < t9 else 0.0
if not t10: pass  # jz to LBLt7 (lowering placeholder)
t11 = 10.0
t12 = rt.create_square(t11)
s = t12
t13 = 15.0
t14 = i * t13
t15 = 15.0
t16 = j * t15
rt.move(s, t14, t16)
t17 = None
t18 = 1.0
t19 = j + t18
j = t19
# jmp LBLt6
# label LBLt7
t20 = 1.0
t21 = i + t20
i = t21
# jmp LBLt1
# label LBLt2
# function make_grid end
# call make_grid not lowered to runtime (placeholder)
t22 = None
rt.render("output.png")