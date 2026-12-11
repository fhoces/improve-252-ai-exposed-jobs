"""Action 6: read the points of Fig. 1A from the vector drawing of the PDF (page 6, panel A).
Markers: the filled blue circles (3.1 by 3.1 pt). Error bars: blue vertical strokes (not used).
Axis: y ticks are the six short horizontal tick marks at the left spine, labelled -80 to 20 (read on the render, and the
grey zero line sits on the 0 tick); x ticks are the six marks at the bottom spine, labelled 2016 to 2026.
A quarter q of year y is drawn at y + (q - 1) / 4 (the first marker sits 2.75 pt, one quarter, apart from the next,
and 11.02 pt before the 2016 tick). Writes inputs/fig1a_points.csv."""
import os, sys
import fitz, numpy as np, pandas as pd
IMP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = sys.argv[1]  # the paper's PDF (see README)
p = fitz.open(PDF)[5]
dr = [x for x in p.get_drawings() if x['rect'].x0 >= 75 and x['rect'].x1 <= 280 and x['rect'].y0 >= 70 and x['rect'].y1 <= 215]
blue = lambda c: c is not None and abs(c[0] - 0.2588) < 1e-3 and abs(c[2] - 0.6431) < 1e-3
marks = [x['rect'] for x in dr if x['type'] == 'fs' and blue(x.get('fill')) and abs(x['rect'].width - 3.1) < 0.2]
bars = [x['rect'] for x in dr if x['type'] == 's' and blue(x.get('color')) and x['rect'].width < 0.01]
yt = sorted(x['rect'].y0 for x in dr if x['type'] == 'fs' and x['rect'].height < 0.01 and x['rect'].width < 2)
xt = sorted(x['rect'].x0 for x in dr if x['type'] == 'fs' and x['rect'].width < 0.01 and x['rect'].height < 2)
ylab = [20, 0, -20, -40, -60, -80]  # top to bottom, as printed
xlab = [2016, 2018, 2020, 2022, 2024, 2026]
ay = np.polyfit(yt, ylab, 1); ax = np.polyfit(xt, xlab, 1)
ry = np.max(np.abs(np.polyval(ay, yt) - ylab)); rx = np.max(np.abs(np.polyval(ax, xt) - xlab))
grey = [x['rect'] for x in dr if x['type'] == 's' and x.get('color') and abs(x['color'][0] - 0.6999) < 1e-3]
cx = np.array([(r.x0 + r.x1) / 2 for r in marks]); cy = np.array([(r.y0 + r.y1) / 2 for r in marks])
o = np.argsort(cx); cx, cy = cx[o], cy[o]
t = np.polyval(ax, cx); v = np.polyval(ay, cy)
yr = np.floor(t + 1e-6).astype(int); q = np.round((t - yr) * 4).astype(int) + 1
pts = pd.DataFrame(dict(year=yr, quarter=q, x_pt=cx.round(3), y_pt=cy.round(3), t=t.round(4), value_pct=v.round(3)))
pts['ratio'] = 1 + pts.value_pct / 100
pts.to_csv(os.path.join(IMP, 'inputs/fig1a_points.csv'), index=False)
print(f'markers {len(marks)}; error bars {len(bars)}; y ticks {len(yt)} at {np.round(yt, 2).tolist()}; x ticks {len(xt)} at {np.round(xt, 2).tolist()}')
print(f'y calibration: {ay[0]:.5f} percent per pt (largest tick residual {ry:.2e}); x calibration: {ax[0]:.5f} years per pt (largest tick residual {rx:.2e})')
print(f'grey zero line at y = {grey[0].y0:.2f} pt reads {np.polyval(ay, grey[0].y0):.3f}')
print(f'quarter spacing check: offsets from the quarter grid, max {np.max(np.abs((t - yr) * 4 - (q - 1))):.4f} of a quarter; quarters {pts.year.iloc[0]}Q{pts.quarter.iloc[0]} to {pts.year.iloc[-1]}Q{pts.quarter.iloc[-1]}, duplicates {pts.duplicated(["year", "quarter"]).sum()}')
# each marker should sit inside one error bar at the same x
inbar = sum(any(abs(b.x0 - x) < 0.05 and b.y0 - 0.05 <= y <= b.y1 + 0.05 for b in bars) for x, y in zip(cx, cy))
print(f'markers inside an error bar at the same x: {inbar} of {len(cx)}')
lo = pts.loc[pts.value_pct.idxmin()]
print(f'lowest point {int(lo.year)}Q{int(lo.quarter)} {lo.value_pct:.2f}; 2025Q3 {pts[(pts.year == 2025) & (pts.quarter == 3)].value_pct.iloc[0]:.2f}')
print(pts.to_string(index=False))
