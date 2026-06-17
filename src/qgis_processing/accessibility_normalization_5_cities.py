from qgis.core import (
    QgsProcessing,
    QgsProcessingAlgorithm,
    QgsProcessingParameterFile,
    QgsProcessingParameterFileDestination
)

import geopandas as gpd
import pandas as pd
import os
import glob

class MergeMultiCity(QgsProcessingAlgorithm):

    INPUT_FOLDER = 'INPUT_FOLDER'
    OUTPUT = 'OUTPUT'

    def initAlgorithm(self, config=None):

        self.addParameter(
            QgsProcessingParameterFile(
                self.INPUT_FOLDER,
                'Folder containing GeoJSON files',
                behavior=QgsProcessingParameterFile.Folder
            )
        )

        self.addParameter(
            QgsProcessingParameterFileDestination(
                self.OUTPUT,
                'Output merged GeoJSON',
                fileFilter='GeoJSON (*.geojson)'
            )
        )

    def processAlgorithm(self, parameters, context, feedback):

        input_folder = self.parameterAsFile(parameters, self.INPUT_FOLDER, context)
        output_file = self.parameterAsFileOutput(parameters, self.OUTPUT, context)

        feedback.pushInfo("Reading input files...")

        files = glob.glob(os.path.join(input_folder, "*.geojson"))

        if len(files) == 0:
            raise Exception("No GeoJSON files found in folder!")

        gdfs = []

        for f in files:
            feedback.pushInfo(f"Loading: {os.path.basename(f)}")
            gdfs.append(gpd.read_file(f))

        merged = gpd.GeoDataFrame(pd.concat(gdfs, ignore_index=True))

        feedback.pushInfo(f"Total merged rows: {len(merged)}")

        # ---------------------------------------------------
        # COLUMN DETECTION
        # ---------------------------------------------------

        def get_cols(prefix):
            return [c for c in merged.columns if c.startswith(prefix)]

        categories = {
            "acc_com": get_cols("acc_com"),
            "acc_edu": get_cols("acc_edu"),
            "acc_ent": get_cols("acc_ent"),
            "acc_hlt": get_cols("acc_hlt") + get_cols("acc_hlth"),
            "acc_liv": get_cols("acc_liv"),
            "acc_work": get_cols("acc_work"),
        }

        feedback.pushInfo(f"Detected categories: {categories}")

        # ---------------------------------------------------
        # MERGE + NULL HANDLING
        # ---------------------------------------------------

        for new_col, cols in categories.items():

            if len(cols) == 0:
                feedback.pushInfo(f"No columns found for {new_col}, filling 0")
                merged[new_col] = 0
                continue

            feedback.pushInfo(f"Merging {new_col} from {cols}")

            merged[new_col] = merged[cols].bfill(axis=1).iloc[:, 0]

            # NULL → 0
            merged[new_col] = merged[new_col].fillna(0)

            # ensure numeric
            merged[new_col] = merged[new_col].astype(float)

        # ---------------------------------------------------
        # DROP OLD COLUMNS
        # ---------------------------------------------------

        all_old_cols = []
        for cols in categories.values():
            all_old_cols.extend(cols)

        merged = merged.drop(columns=all_old_cols, errors="ignore")

        # ---------------------------------------------------
        # SAVE OUTPUT
        # ---------------------------------------------------

        if os.path.exists(output_file):
            os.remove(output_file)

        merged.to_file(output_file, driver="GeoJSON")

        feedback.pushInfo("✅ Merge completed successfully!")

        return {self.OUTPUT: output_file}

    def name(self):
        return "merge_multicity_accessibility"

    def displayName(self):
        return "Merge Multi-City Accessibility (NULL Safe)"

    def group(self):
        return "Accessibility Tools"

    def groupId(self):
        return "accessibility_tools"

    def createInstance(self):
        return MergeMultiCity()