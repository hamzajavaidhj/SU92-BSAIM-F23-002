# Part B answers (numbers in partB_output.txt; figure partB_overplot.png)
1. sizes=(4, 2356) pt^2. 4 pt^2 (2 pt wide) is still visible with an edge; 2,356 pt^2 (about 49 pt wide) does not swallow neighbours. Diameter ratio 24.3; area = 2356 x pop/max, so radius goes as the square root.
2. The cluster is visible in all four, because it sits apart. Opaque: visible, but its density is not. alpha=0.08, hexbin (gridsize=45) and KDE show it is dense. I would publish the hexbin: it shows counts and does not smooth.
3. gdp_pc median: min-max 0.017, z-score -0.225 (max 7.5), rank 0.508. PCA: PC1 67.5% + PC2 16.2% = 83.7%, so a two-axis picture misses 16.3%.
4. Four northernmost: 10.51% spherical vs 11.08% in degrees; D21 most distorted (2.147% to 2.266%). Mercator inflates by 1.24x-1.49x (1.34x overall), unevenly, so it changes how much ink each district gets; a choropleth needs equal area.
5. 1 of 40 outside (U32), so the case 6 map is essentially noise. 9 vs 18 per 100,000: 18 reaches the upper 95% limit at about 42,700 people (roughly a 50% chance of detection); 80% power needs about 110,000.
