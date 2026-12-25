
"""
A minimal fire simulator program
"""

# local imports
from basis import *

# python library imports
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

def fire_update(canvas: np.ndarray, source_heat: int, update_freq:int = 1) -> np.ndarray:    
    """rudimentary simulation based on physical intuition"""

    for _ in range(update_freq):
        # define upwards growth
        # higher intensities are more likely to move upwards
        rise_resistance = np.random.rand(canvas.shape[0], canvas.shape[1]) # generate a set of numbers of each cell
        rise_rows_source, rise_cols_source = np.where(canvas / 10 > rise_resistance)    # identify cells
        rise_rows_target = rise_rows_source - 1 # already ordered
        canvas[tuple((rise_rows_target, rise_cols_source))] = canvas[tuple((rise_rows_source, rise_cols_source))]   # shift cells up

        diffusion_susceptibility = np.random.rand(canvas.shape[0], canvas.shape[1]) # use a better distribution here    # diffusion_susceptibility = np.array([1, 2, 9, 8, 7, 3, 4, 8, 7, 9], dtype = np.float64)/10
        diffusion_susceptibility_source = np.where(canvas / 10 > diffusion_susceptibility)    # identify cells
        canvas[diffusion_susceptibility_source] -= 1    # drop value by one

        # # arbitrary appearances after disappearance
        #     # if value is between 0 and 2
        #     # stochastically increase the value by one

        # impose PBC
        # define wind speed - constant horizontal shift in the flames
        wind_speed = 1  # basic drift for testing
        canvas = np.roll(canvas, -wind_speed, axis = 1)

        # re-impose source
        canvas[-1, :] = source_heat   # highest intensity

    return canvas

def doom_update1(canvas:np.ndarray, source_heat = int, update_freq:int = 1) -> np.ndarray:
    """replicating doom-like visuals manually"""
    
    # update parameters
    dx = 1
    di = 4

    for _ in range(update_freq):
        # use np.indices to track scattering
        row_inds, col_inds = np.indices(canvas[1:,:].shape)
        new_row_inds = row_inds     # source will be added at the bottom
        new_canvas = np.zeros(shape = canvas[1:,:].shape) - 1
    
        # pixel scattering
        weights = np.hstack((np.ones(dx),2, np.full(dx, 3)))
        scatter_bias = weights / weights.sum()
        scatter_dx = np.random.choice(np.arange(-dx, dx + 1), size = canvas[1:,:].shape, p = scatter_bias)
        
        # scatter_dx = np.random.randint(-dx, dx+1, size = canvas[1:,:].shape)   # add scatter wind bias later
        
        new_col_inds = np.clip(col_inds + scatter_dx, 0, np.max(col_inds))

        # intensity decay
        decay_di = np.random.randint(0, di+1, size = canvas[1:,:].shape)     # loss of intensity
        intensity = np.maximum(canvas[1:, :] - decay_di, 0)

        # implement scattering
        np.maximum.at(new_canvas, (new_row_inds, new_col_inds), intensity)


        # # persistance for cell where nothing scatters                       # pixelated-without
        # # new_canvas = np.where(new_canvas < 0, intensity, new_canvas)      # dense-flat
        # new_canvas = np.where(new_canvas < 0, canvas[1:,:], new_canvas)     # dense flat
        new_canvas = np.where(new_canvas < 0, canvas[:-1,:], new_canvas)    # doom-like - perfect persistence

        # decay_di_pers = np.random.randint(0, di+1, size = canvas[:-1,:].shape)    # decaying thermal persistence
        # intensity_pers = np.maximum(canvas[:-1, :] - decay_di_pers, 0)
        # new_canvas = np.where(new_canvas < 0, intensity_pers, new_canvas)

        source = np.full((1, canvas.shape[1]), source_heat, dtype=np.int64)
        new_canvas = np.vstack((new_canvas, source))
        canvas = new_canvas

    return canvas

def doom_update2(canvas:np.ndarray, source_heat:int, update_freq:int = 1) -> np.ndarray:
    """sequential doom code"""

    # simulation parameters
    length, breadth = canvas.shape

    # create a writable copy of the canvas
    canvas = np.array(canvas, dtype = np.int16, copy = True)

    for _ in range(update_freq):

        # re-impose source
        canvas[-1, :] = source_heat     # use 36 for original Doom intensity range

        # generate random numbers for scattering and cooling
        # both processes are governed by the same random number
        weights = np.array([1, 2, 2, 1])
        scatter_bias = weights / weights.sum()
        scatter_rand = np.random.choice(np.arange(4), size = canvas[1:, :].shape, p = scatter_bias)

        # sequential propagation - column wise, top to bottom
        for col in range(breadth):
            for row in range(1, length):

                # obtain current pixel intensity
                intensity = canvas[row, col]

                # implement cold pixel propagation
                if intensity == 0:
                    canvas[row - 1, col] = 0

                else:

                    # determine scattering and intensity decay
                    rand = scatter_rand[row - 1, col]

                    scatter_dx = 1 - rand
                    decay_di = rand % 2

                    # determine destination coordinates
                    new_row = row - 1
                    new_col = col + scatter_dx

                    # impose clamped horizontal boundary conditions
                    new_col = min(max(new_col, 0), breadth - 1)

                    # implement scattering and cooling simultaneously
                    # sequential overwriting instead of maximum intensity
                    canvas[new_row, new_col] = intensity - decay_di

        # thermal persistence is implicit
        # pixels which receive no incoming intensity remain unchanged

    return canvas

def fire_frame(frame,canvas, source_heat, update_freq = 1):
    # canvas.set_data(fire_update(canvas.get_array(), source_heat, update_freq))
    canvas.set_data(doom_update1(canvas.get_array(), source_heat, update_freq))
    # canvas.set_data(doom_update2(canvas.get_array(), source_heat, update_freq))
    
    return canvas

def fire_main():

    # simulation parameters
    time = 1000
    length = 125
    breadth = 2*length
    source_heat = 37
    update_freq = 1
    fps = 30/update_freq           # speed of the flame
    dpi = 150

    # plotting parameters
    # fig, ax = plt.subplots(1, 1, figsize = (8,4), constrained_layout = True)
    fig, ax = plt.subplots(1, 1, figsize=(8,4))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    ax.set_axis_off()
    
    # define source of fire at the base
    blank_canvas = np.zeros((length, breadth), dtype = np.int8)
    blank_canvas[-1, :] = source_heat   # highest intensity
    fire_canvas = ax.imshow(blank_canvas, cmap = "afmhot", vmin = 0, vmax = source_heat, interpolation = "nearest")
    # fire_canvas = ax.imshow(blank_canvas, cmap = doom_cmap, vmin = 0, vmax = source_heat, interpolation = "nearest")

    fire_animation = FuncAnimation(fig = fig, func = fire_frame, frames = time,
                                 fargs = (fire_canvas, source_heat, update_freq), repeat = False,
                                 interval = np.round(1000/fps))
    
    writer = PillowWriter(fps=fps)
    fire_animation.save(f"./figures/doom_fire_fps{fps}_s{source_heat}_L{length}.gif", writer=writer, dpi=150)

    plt.show()
    plt.pause(20)
    plt.close()
        

if __name__ == "__main__":
    fire_main()


# good parameters 
# sh = 10/12/15, di = 1
# sh = 25, di = 2
# sh = 37, di = 4


# 1. 30-15-125
# 2. 