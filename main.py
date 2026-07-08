import geopandas as gpd
from shapely.geometry import Point
import matplotlib.pyplot as plt
import config
import vizualyzer
from objectnat import simulate_noise
import warnings

def noise_simulation(obstacles: gpd.GeoDataFrame, trees: gpd.GeoDataFrame, start_p: gpd.GeoDataFrame):
    """
    Simulates noise propagation from start points, considering obstacles and trees.

    This function retrieves simulation parameters from the global `config` module 
    and delegates the core noise calculation to the `simulate_noise` function. 
    It accounts for source noise levels, standard absorption ratios, tree resolution, 
    air temperature, target noise thresholds, decibel simulation steps, maximum 
    reflections, and dead area radius.

    Parameters
    ----------
    obstacles : gpd.GeoDataFrame
        A GeoDataFrame containing the geometric data of obstacles that reflect 
        or block noise.
    trees : gpd.GeoDataFrame
        A GeoDataFrame containing the geometric data of trees that absorb noise.
    start_p : gpd.GeoDataFrame
        A GeoDataFrame containing the geometric data of the noise source points.

    Returns
    -------
    object
        The result of the `simulate_noise` function, typically a GeoDataFrame 
        or a spatial object representing the simulated noise propagation areas.

    Notes
    -----
    This function relies on the following global configuration variables from 
    the `config` module:
        - `config.SOURCE_NOISE_DB`
        - `config.STANDART_ABSORB_RATIO`
        - `config.TREE_RESOLUTION`
        - `config.AIR_TEMPERATURE`
        - `config.TARGET_NOISE_DB`
        - `config.DB_SIM_STEP`
        - `config.REFLECTION_N`
        - `config.DEAD_AREA_R`
    """
    
   
    source_noise_db = config.SOURCE_NOISE_DB
    standart_absorb_ratio = config.STANDART_ABSORB_RATIO
    tree_resolution  = config.TREE_RESOLUTION
    air_temperature = config.AIR_TEMPERATURE
    target_noise_db = config.TARGET_NOISE_DB
    target_noise_d = config.DB_SIM_STEP
    reflection_n = config.REFLECTION_N
    dead_area_r = config.DEAD_AREA_R
    source_noise_hz = config.SOURCE_NOISE_HZ

    noise = simulate_noise(
        source_points=start_p,
        obstacles=obstacles,
        source_noise_db=source_noise_db,  
        standart_absorb_ratio=standart_absorb_ratio, 
        trees=trees,  
        tree_resolution=tree_resolution,  
        air_temperature=air_temperature, 
        target_noise_db=target_noise_db,  
        db_sim_step=target_noise_d, 
        reflection_n=reflection_n,
        dead_area_r=dead_area_r 
    )

    return noise

def save_plot(fig: plt.Figure, path: str):
    """Saves a matplotlib Figure object to a specified file path.
    
    Args:
        fig (plt.Figure): The matplotlib Figure object to be saved.
        path (str): The destination file path where the plot will be saved.
    """
    fig.savefig(path, dpi=300, bbox_inches='tight')
    print(f"Plot saved:{path}")

def processor(shows_point, obstacles, trees, label, output_path):
    """
    Executes the main workflow for noise simulation and visualization.
    
    This function initializes a GeoDataFrame with source noise parameters, 
    runs a noise simulation considering obstacles and trees, generates a 
    visualization plot, and saves the resulting plot to the specified output path.
    
    Args:
        shows_point (gpd.GeoSeries): A GeoSeries representing the geometric point 
                                     of the noise source.
        obstacles (object): Spatial data representing obstacles for the simulation.
        trees (object): Spatial data representing trees for the simulation.
        lable (str): The label or title to be used for the visualization plot.
        output_path (str): The file path where the generated plot will be saved.
    
    Returns:
        None
    """
    start_p = gpd.GeoDataFrame(data=[[config.SOURCE_NOISE_DB, config.SOURCE_NOISE_HZ]],
                            geometry=shows_point,
                            columns=['source_noise_db', 'geometric_mean_freq_hz'], crs=4326)
    
    noise = noise_simulation(obstacles=obstacles, trees=trees, start_p=start_p)
    fig, ax = vizualyzer.plot_maker(obstacles=obstacles, trees=trees, noise=noise, 
                                    shows_point=shows_point, label=label)
    
    save_plot(fig, output_path)

if __name__ == '__main__':
    warnings.filterwarnings('ignore')

    noise_dict = {
    'Primorsk' : ([Point(30.2372135, 59.9702136)], 'Многофункциональная\nсобытийная площадка'), 
    'Lopuchin' : ([Point(30.3036651, 59.9761695)], 'Многофункциональная\nсобытийная площадка'),
    'Popov' : ([Point(30.3110580, 59.9676478)], 'Зона для проведения\nмероприятий и ярморок')
    }
    
    input_obstacles = 'data/petro_buildings.parquet'
    input_trees = 'data/petro_trees_edit.parquet'
    obstacles = gpd.read_parquet(input_obstacles)
    trees = gpd.read_parquet(input_trees)

    for key, value in noise_dict.items():
        output_path = f'data/noise_map_{key}.jpg'
        shows_point, label = value
        processor(shows_point=shows_point, obstacles=obstacles, 
            trees=trees, label=label, output_path=output_path)