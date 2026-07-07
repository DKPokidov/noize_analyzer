import contextily as ctx
import matplotlib.pyplot as plt
import geopandas as gpd

def plot_maker(obstacles: gpd.GeoDataFrame, trees: gpd.GeoDataFrame, 
               noise: gpd.GeoDataFrame, shows_point: tuple, label: str):
    """Generates and visualizes a noise impact map within a 500m buffer around a specific point.
    
    This function processes geospatial data for obstacles (buildings), trees, and noise levels,
    reprojects them to WGS84 (EPSG:4326), and clips them to a 500-meter buffer calculated 
    in a metric CRS (UTM zone 36N for St. Petersburg). It then plots a multi-layered map 
    including a basemap, buildings, trees, noise levels, and the central point of interest.
    
    Args:
        obstacles (gpd.GeoDataFrame): A GeoDataFrame containing obstacle geometries (e.g., buildings).
        trees (gpd.GeoDataFrame): A GeoDataFrame containing tree geometries.
        noise (gpd.GeoDataFrame): A GeoDataFrame containing noise pollution data. 
            Must include a 'noise_level' column for the colormap.
        shows_point (tuple): A tuple containing a single Shapely geometry (Point) 
            representing the center of the analysis area.
        label (str): The label for the central point, used in the map legend.
    
    Returns:
        tuple[matplotlib.figure.Figure, matplotlib.axes.Axes]: A tuple containing the 
            matplotlib Figure and Axes objects with the rendered plot.
    """
    
    target_crs = 4326
    target_crs_metric = 32636  # UTM зона 36N для Петербурга
    
    trees_wgs84 = trees.to_crs(target_crs)
    buildings_wgs84 = obstacles.to_crs(target_crs)
    noise_wgs84 = noise
    
    # создаем буфер
    mid_point = gpd.GeoSeries([shows_point[0]], crs=target_crs)
    noise_point1 = gpd.GeoSeries([shows_point[0]], crs=target_crs)
    
    # Переводим в метрическую проекцию для буфера
    mid_point_metric = mid_point.to_crs(target_crs_metric)
    buffer_500m_metric = mid_point_metric.buffer(500)
    
    # Возвращаем буфер в WGS84 для отображения
    buffer_500m = buffer_500m_metric.to_crs(target_crs)
    
    # Ограничиваем данные буфером
    buildings_buffer = buildings_wgs84[buildings_wgs84.intersects(buffer_500m.iloc[0])]
    trees_buffer = trees_wgs84[trees_wgs84.intersects(buffer_500m.iloc[0])]
    noise_buffer = noise_wgs84[noise_wgs84.intersects(buffer_500m.iloc[0])]
    
    # Визуализация
    bounds = buffer_500m.total_bounds
    
    fig, ax = plt.subplots(figsize=(14, 12))
    ax.set_xlim(bounds[0], bounds[2])
    ax.set_ylim(bounds[1], bounds[3])
    
    # СЛОЙ 1: Подложка
    ctx.add_basemap(ax, source=ctx.providers.CartoDB.Positron, crs=target_crs, zoom=15)
    
    # СЛОЙ 2: Здания
    if len(buildings_buffer) > 0:
        buildings_buffer.plot(ax=ax, color='lightgray', edgecolor='black', 
                            linewidth=0.3, alpha=0.7, label='Здания', zorder=5)
    
    # СЛОЙ 3: Деревья
    if len(trees_buffer) > 0:
        trees_buffer.plot(ax=ax, color='green', edgecolor='darkgreen', 
                        linewidth=0.2, alpha=0.5, label='Деревья', zorder=10)
    
    # СЛОЙ 4: Шум
    if len(noise_buffer) > 0:
        noise_buffer.plot(ax=ax, 
                        column='noise_level', 
                        cmap='YlOrRd',
                        legend=True, 
                        alpha=0.8, 
                        zorder=15,
                        legend_kwds={'shrink': 0.6,
                                   'label': 'Уровень шума (дБ)'})
    
    # СЛОЙ 5: Центр/точка
    noise_point1.plot(ax=ax, color='darkred', marker='.', markersize=500, 
                     label=label, zorder=20)
    
    # Настройки
    ax.set_title('Моделирование шумового воздействия', fontsize=14, fontweight='bold')
    ax.set_axis_off()
    
  
    ax.legend(loc='lower left',
             fontsize=12,
             title_fontsize=14,
             frameon=True,
             framealpha=1,
             fancybox=True)
    
    plt.tight_layout()
    
    return fig, ax
