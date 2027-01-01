# Bonus F3: the leak as a curve

For questionnaire_arm there is nothing to learn, so any accuracy above chance in the leaked version comes from
choosing, out of 496 columns, the ones that matched these particular labels by luck. With 100 rows such luck is
large (leaked 0.69, honest 0.47). As n grows, chance correlations shrink, and the gap falls to about 0.03 at 9,000
without reaching zero. The honest values move around 0.50 because each size is a single subsample.
For diagnosis the real signal is strong: the truly informative columns are selected whether or not the test rows
are visible, so the two curves almost coincide at every n.
A published accuracy from a small study with many candidate features and a modest effect should therefore be
treated with caution unless selection was done inside cross-validation.
The code is wrong in both cases; it only happens to cost little when the signal is strong.
