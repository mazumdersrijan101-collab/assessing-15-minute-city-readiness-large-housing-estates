from qgis.core import QgsProcessing
from qgis.core import QgsProcessingAlgorithm
from qgis.core import QgsProcessingParameterFile
from qgis.core import QgsProcessingParameterString
from qgis.core import QgsProcessingParameterFileDestination
import geopandas as gpd
import os

class H3HeatmapJoin(QgsProcessingAlgorithm):

    BASE_GRID = 'BASE_GRID'
    HEATMAP_FOLDER = 'HEATMAP_FOLDER'
    BASE_JOIN = 'BASE_JOIN'
    HEAT_JOIN = 'HEAT_JOIN'
    OUTPUT = 'OUTPUT'

    def initAlgorithm(self, config=None):

        self.addParameter(
            QgsProcessingParameterFile(
                self.BASE_GRID,
                'Base H3 Grid (GeoJSON)',
                behavior=QgsProcessingParameterFile.File
            )
        )

        self.addParameter(
            QgsProcessingParameterFile(
                self.HEATMAP_FOLDER,
                'Folder containing heatmap GeoJSON files',
                behavior=QgsProcessingParameterFile.Folder
            )
        )

        self.addParameter(
            QgsProcessingParameterString(
                self.BASE_JOIN,
                'Base join column',
                defaultValue='h3_index_heatmap_str'
            )
        )

        self.addParameter(
            QgsProcessingParameterString(
                self.HEAT_JOIN,
                'Heatmap join column',
                defaultValue='h3_index'
            )
        )

        self.addParameter(
            QgsProcessingParameterFileDestination(
                self.OUTPUT,
                'Output joined GeoJSON',
                fileFilter='GeoJSON (*.geojson)'
            )
        )

    def processAlgorithm(self, parameters, context, feedback):

        base_grid_path = self.parameterAsFile(parameters, self.BASE_GRID, context)
        heatmap_folder = self.parameterAsFile(parameters, self.HEATMAP_FOLDER, context)
        base_join_col = self.parameterAsString(parameters, self.BASE_JOIN, context)
        heatmap_join_col = self.parameterAsString(parameters, self.HEAT_JOIN, context)
        output_path = self.parameterAsFileOutput(parameters, self.OUTPUT, context)

        feedback.pushInfo("Loading base grid...")

        grid = gpd.read_file(base_grid_path)
        grid[base_join_col] = grid[base_join_col].astype(str)

        feedback.pushInfo(f"Grid loaded: {len(grid)} cells")

        files = [f for f in os.listdir(heatmap_folder) if f.endswith(".geojson")]
        feedback.pushInfo(f"Found {len(files)} heatmap files")

        all_acc_columns = []

        for file in files:

            path = os.path.join(heatmap_folder, file)
            feedback.pushInfo(f"Processing: {file}")

            heatmap = gpd.read_file(path)
            heatmap[heatmap_join_col] = heatmap[heatmap_join_col].astype(str)

            acc_cols = [c for c in heatmap.columns if c.startswith("acc_")]

            if len(acc_cols) == 0:
                feedback.pushInfo("No acc_ columns found, skipping")
                continue

            feedback.pushInfo(f"Using columns: {acc_cols}")

            all_acc_columns.extend(acc_cols)

            subset = heatmap[[heatmap_join_col] + acc_cols]

            grid = grid.merge(
                subset,
                left_on=base_join_col,
                right_on=heatmap_join_col,
                how="left"
            )

            if heatmap_join_col in grid.columns:
                grid = grid.drop(columns=[heatmap_join_col])

        # ---------------------------------------------------
        # HANDLE NULL VALUES
        # ---------------------------------------------------

        feedback.pushInfo("Replacing NULL values with 0...")

        for col in all_acc_columns:

            if col in grid.columns:

                grid[col] = grid[col].fillna(0)
                grid[col] = grid[col].astype(float)

        feedback.pushInfo("NULL values handled")

        # ---------------------------------------------------
        # SAVE OUTPUT
        # ---------------------------------------------------

        feedback.pushInfo("Saving output...")

        grid.to_file(output_path, driver="GeoJSON")

        feedback.pushInfo("Join completed successfully")

        return {self.OUTPUT: output_path}

    def name(self):
        return "h3_heatmap_join"

    def displayName(self):
        return "H3 Heatmap Join Tool"

    def group(self):
        return "Accessibility Tools"

    def groupId(self):
        return "accessibility_tools"

    def createInstance(self):
        return H3HeatmapJoin()