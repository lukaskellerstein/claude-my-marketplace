from repro import *
s = school(); s.siblings()
s.place("Ema", minutes=30); s.drafts(); s.send()      # 5400
print("first:", inv(s, "Trio"))
s.place("Filip", minutes=45, start="16:00"); s.world.flush()   # dearer, 7800
for i in inv(s, "Trio"): print("invoice:", i)
print("billed in total:", sum(i[3] for i in inv(s, "Trio")), " expected with 10% off the cheaper child:", 5400 + 7800 - 540)
