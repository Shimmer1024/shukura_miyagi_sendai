# Neutral V8 expression is a closed crescent on both sides.
for fc in fcset(lids):
 right='Blink.R' in fc.data_path
 tracks=[(1,1),(151,1),(160,.35),(171,.35),(176,1),(186,1),
 (229,1),(239,.18),(246,0),(252,0),(255,1),(258,1),(263,.1),(272,.14),(282,1),
 (400,1),(407,.41),(413,.39),(418,1),(610,1),(620,.21),(626,.2),(634,1),
 (785,1),(794,.04),(799,0)]
 if right:tracks.extend([(804,1),(815,1),(821,.06)])
 else:tracks.extend([(806,.015),(814,.03),(821,.04)])
 tracks.extend([(828,.05),(838,1),(960,1)])
 write(fc,0,tracks)
