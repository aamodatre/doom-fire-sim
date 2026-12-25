# A simple fire simulator

> An experiment in procedurally generated flames, combining one part physics-inspired modelling and two parts stochastic generation.

In this short hobby project, I try to recreate the well-known fire effect from the PlayStation version of *DOOM*. While DOOM generates its flames using a simple cellular automaton, iterating sequentially over a canvas, I begin with a physically motivated model of rising heat. I then modify the evolution rules to more closely resemble the DOOM fire effect. Like the original, all three variants use a simple 2D rectangular canvas, with a constant source of heat at the bottom. The simulations are implemented in Python using NumPy and animated using Matplotlib.

## 1. A physically motivated first attempt

The initial model (`fire_update()`) is based on three physical approximations:

- **Buoyancy-inspired propagation:** hotter cells are more likely to transfer their intensity to the cell above.
- **Cooling:** each cell may lose one intensity unit, with a probability that increases with its current intensity.
- **Wind:** the entire field is translated horizontally using `np.roll()`, with periodic horizontal boundaries.

While inspired by physical processes, these rules neither conserve thermal energy nor solve a fluid-flow equation. Cooling is stochastically modelled to approximate exponential decay, i.e., hotter cells have a higher propensity to lose heat than their cooler counterparts. In this implementation, the cooling probability is proportional to intensity up to a maximum of one, beyond which the decay is deterministic. Cooling and upward propagation are treated independently.

![Heat rising with a horizontal drift](https://media.githubusercontent.com/media/aamodatre/doom-fire-sim/main/figures/doom_fire_fps25.0_s10_L64.gif)

In suitable simulation regimes, this model produces convincing pixelated flames, though it diverges significantly from the more captivating and irregular flame structures characteristic of DOOM.

## 2. Towards the DOOM fire

An apparent shortcoming of the first model is its global wind bias: translating the entire canvas introduces drift but does not produce local lateral mixing. In this iteration (`doom_update1()`), I replace this with biased stochastic scattering, allowing each cell to propagate its intensity upwards with a random horizontal displacement. Cooling is applied to the propagated intensity, although the scattering and cooling probabilities are still sampled independently.

The implementation is vectorized and updates the canvas synchronously. When multiple cells scatter into the same destination, the highest incoming intensity is retained. An important addition is **thermal persistence**: if a cell receives no input from the scattering process in the row below, it maintains its previous intensity without any loss. Adding a decay to these persistent cells is, of course, also possible. Allowing cells to retain their local thermal history, rather than filling every unvisited cell from the row below, gives the flames a more convincing flickering structure.

![Vectorized fire simulation](https://media.githubusercontent.com/media/aamodatre/doom-fire-sim/main/figures/doom_fire_fps30.0_s15_L125.gif)

The resulting model is closer to DOOM in appearance, while retaining its own evolution rules. The lateral scattering is best understood as stochastic advection or dispersal, rather than physical thermal diffusion driven by temperature gradients.

## 3. A more faithful sequential update

This final variant (`doom_update2()`) follows the [documented DOOM-style algorithm](https://fabiensanglard.net/doom_fire_psx/) more closely: cells are processed sequentially and in place, later arrivals overwrite earlier ones, and scattering and cooling share a random number. Cold cells propagate directly upwards, while unvisited cells implicitly retain their previous values.

The implementation retains clamped horizontal boundaries, rather than reproducing the exact edge behaviour of the original flattened-array algorithm.

![Sequential fire simulation](https://media.githubusercontent.com/media/aamodatre/doom-fire-sim/main/figures/doom_fire_fps30.0_s36_L125.gif)

### 3.1. Comparing the vectorized and sequential models at larger scales

Unlike the sequential model, the vectorized version preferentially preserves higher intensities during collisions. This reduces the effective cooling of competing arrivals and helps explain its broader, cloud-like flame structure at larger canvas sizes. The sequential version allows colder cells to overwrite hotter ones and tends to retain finer, more distinct flame tongues.

Interestingly, at smaller canvas sizes the two models can appear visually similar, while their distinct evolution rules become more apparent on larger canvases. Differences in scattering distributions and update order may also contribute to this behaviour.

| Vectorized model | Sequential model |
| --- | --- |
| ![Vectorized flames on the larger canvas](https://media.githubusercontent.com/media/aamodatre/doom-fire-sim/main/figures/doom_fire_fps30.0_s36_L400_d1.gif) | ![Sequential flames on the larger canvas](https://media.githubusercontent.com/media/aamodatre/doom-fire-sim/main/figures/doom_fire_fps30.0_s36_L400_d2.gif) |

## 4. A small numerical comparison

Mean flame height (cells above the source):

| Model | 100 × 200, 15 levels | 200 × 400, 37 levels |
| --- | ---: | ---: |
| `fire_update()` | 16.2 | 38.1 |
| `doom_update1()` | 75.1 | 196.5 |
| `doom_update2()` | 39.3 | 102.7 |

Each configuration was run for 500 updates with three random seeds. Flame height is defined as the height of the highest cell with intensity ≥ 2 in each interior column, averaged across columns, seeds and 20 snapshots in the final 100 updates (10 columns excluded on either side). Source intensities were 14 and 36, respectively, corresponding to 15 and 37 discrete intensity levels. The sequential loop was compiled for the numerical experiment without changing its update rules.

The larger vectorized result approaches the top boundary, so its natural flame height is not fully resolved. Since both the canvas size and the source intensity change between configurations, these results are illustrative comparisons, not a controlled study of either parameter or individual mechanisms, nor a rendering-speed benchmark.

## Reference

1. Fabien Sanglard, [How DOOM fire was done](https://fabiensanglard.net/doom_fire_psx/) (2018), a documented reconstruction of the console fire effect.
