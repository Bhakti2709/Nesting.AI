(--------------------------------------------------)
( LASERNEST AI - INDUSTRIAL CNC G-CODE POSTPROCESSOR )
( SHEET SIZE: 3000.0 x 1500.0 MM )
( FEED RATE: 3000.0 MM/MIN | POWER: 3000.0 W )
(--------------------------------------------------)
G90 (Absolute Positioning)
G21 (Units in Millimeters)
G00 Z5.0 (Retract Nozzle Safe Height)
M05 (Laser OFF)
F3000 (Set Cutting Feed Rate)

(--- START CUTTING Bracket A AT (50.0, 50.0) ROTATION 0.0° ---)
G00 X50.000 Y50.000
G00 Z0.0 (Pierce Height)
M03 (Laser ON)
G04 P100 (Pierce Delay 100ms)
G01 X130.000 Y50.000
G01 X130.000 Y110.000
G01 X50.000 Y110.000
G01 X50.000 Y50.000
G01 X50.000 Y50.000
M05 (Laser OFF)
G00 Z5.0 (Retract Nozzle)

G00 X0.0 Y0.0 (Return Home)
M30 (Program End)