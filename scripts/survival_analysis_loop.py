# Copyright (C) 2025 Paolo Vincenzo Fioretti, Michela Roccuzzo, Enrico Saccon, 
# Maria Pennuto, Manuela Basso
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

#----------------------------
# SCRIPT DESCRIPTION
#----------------------------

# Name: survival_analysis_loop
# Author: Michela Roccuzzo
# Affiliation:	Advanced Imaging Core facility (AICF) of CIBIO Department - University of Trento
# Date: 15/10/2025

# This automated pipeline, written in Jython (.py), quantifies neuronal survival over time. 
# Input data consist of pre-processed, single-channel, non–z-stack time-lapse images located in the input folder.  
# The analysis is performed using the ImageJ TrackMate plugin with the StarDist detector extension.  
# The user specifies cell selection criteria based on the following parameters: area, circularity, mean intensity, and contrast.  

# The macro generates two output files: 
# - a CSV file containing, for each image, the number of visible spots (cells) at each time point and the corresponding ratios relative to T0;
# - a log file summarizing, for all processed images, the total number of detected spots (cells) and the number of visible (filtered) spots (cells), per frame. 
# Both files are named after the input directory and automatically saved in the output folder.

# Requires: 
# 			-Trackmate-StarDist extension: https://imagej.net/plugins/trackmate/detectors/trackmate-stardist
#----------------------------

# Python standard libraries
import sys
import os
import io

# To parse the output log 
import re 
import csv
from math import ceil

# Java Swing GUI
from javax.swing import (
    JFileChooser, JFrame, JPanel, JLabel, JTextField, JButton,
    BoxLayout, JOptionPane
)
from java.awt import Dimension
from java.awt.event import ActionListener, MouseListener

# ImageJ / Fiji
from ij import IJ, WindowManager
from ij.text import TextWindow

# TrackMate core
from fiji.plugin.trackmate import (
    Model, Settings, TrackMate, SelectionModel, Logger
)
from fiji.plugin.trackmate.stardist import StarDistDetectorFactory
from fiji.plugin.trackmate.tracking.jaqaman import SparseLAPTrackerFactory
from fiji.plugin.trackmate.gui.displaysettings import DisplaySettingsIO
from fiji.plugin.trackmate.features import FeatureFilter
from fiji.plugin.trackmate.visualization.hyperstack import HyperStackDisplayer


# Spots selection criteria
class InputDialog(JFrame, ActionListener):
    def __init__(self):
        self.setTitle("Cells Selection Criteria")
        self.setSize(300, 220)
        self.setLocationRelativeTo(None)
        self.setDefaultCloseOperation(JFrame.DISPOSE_ON_CLOSE)
        
        self.area_thresh = None
        self.shape_thresh = None
        self.mean_thresh = None
        self.contrast_thresh = None
        self.confirmed = False 

        panel = JPanel()
        panel.setLayout(BoxLayout(panel, BoxLayout.Y_AXIS))

        # Labels and text fields
        self.areaField = self.createLabeledField(panel, "Area threshold:", "501.84")
        self.shapeField = self.createLabeledField(panel, "Shape threshold:", "0.74")
        self.meanField = self.createLabeledField(panel, "Mean threshold:", "1993.62")
        self.contrastField = self.createLabeledField(panel, "Contrast threshold:", "0.11")

        # OK Button
        self.okButton = JButton("OK")
        self.okButton.addActionListener(self)
        panel.add(self.okButton)

        self.add(panel)
        self.setVisible(True)

    def createLabeledField(self, panel, label_text, default_text):
        label = JLabel(label_text)
        field = JTextField(default_text)
        field.setMaximumSize(Dimension(200, 25))
        panel.add(label)
        panel.add(field)
        return field

    def actionPerformed(self, event):
        try:
            self.area_thresh = float(self.areaField.getText())
            self.shape_thresh = float(self.shapeField.getText())
            self.mean_thresh = float(self.meanField.getText())
            self.contrast_thresh = float(self.contrastField.getText())

            self.confirmed = True
            self.dispose()  # Chiude la finestra
        except ValueError:
            print("Please enter valid numeric values for all thresholds.")

# Regular expressions to parse the log file
FILENAME_RE = r"(?P<conc>.*).tif"
CELLS_RE = r"frame (?P<frameId>\d+): (?P<spots>\d+) spots total, (?P<vis>\d+) visible"

def parse_to_csv(log_content="", csv_file="output.csv"):
    """
    This function parses the log content and extracts the filenames and visible spots,
    then writes the results to a CSV file.
    :param log_content: The content of the log file as a string.
    :return: None
    :raises Exception: If the log content is empty
    """
    # Save the CSV rows here
    csv_rows = []

    filename = ""
    vis = list()
    start = True
    for line in log_content.splitlines():
        # First find the different sections in teh log. Each section starts with the TIF filename
        section_match = re.search(FILENAME_RE, line)
        if section_match:
            if not start:
                # A section has ended, so it saves the previous section's data
                # First it calculates the percentage of visible spots
                for i in range(0, len(vis)):
                    vis.append(vis[i]*100.0/vis[0])
                # Then saves the row as: filename, [timestamps], [visible spots]
                csv_rows.append([filename] + vis)
            
            # Change filename and reset section data
            filename = section_match.group("conc")
            if "concatenated" in filename:
                filename = filename.replace("_concatenated", "")
            vis = list()
        else:
            data_match = re.search(CELLS_RE, line)
            if data_match:
                vis.append(float(data_match.group("vis")))
        start = False

    # Include last section data
    if vis != []:
        assert filename != "", "Filename should not be empty at this point"
        for i in range(0, len(vis)):
            vis.append(vis[i]*100.0/vis[0])
        csv_rows.append([filename] + vis)
    
    def padd_csv_rows(csv_row, max_elements):
        """
        Pads the row with zeros to ensure it has the same number of columns as max_elements.
        """
        for row in csv_row:
            new_row = [row[0]]
            n_elements = int((len(row) - 1) / 2)
            max_elements = int((max_elements - 1) / 2)
            # Add the timestamps
            new_row.extend(row[1:n_elements + 1])
            new_row.extend([0] * (max_elements - n_elements))
            # Add the ratios
            new_row.extend(row[n_elements + 1:])
            new_row.extend([0] * (max_elements - n_elements))

            max_elements = max_elements * 2 + 1
            csv_row[csv_row.index(row)] = new_row

    # Make sure that all the rows have the same number of columns
    max_cells = max([len(row) for row in csv_rows])
    for row in csv_rows:
        if len(row) < max_cells:
            padd_csv_rows(csv_rows, max_cells)
    assert all(len(row) == max_cells for row in csv_rows), "Inconsistent number of columns in CSV rows {}".format([len(row) for row in csv_rows])

    # Write to CSV file
    with open(csv_file, "w+") as csvFile:
        csvWriter = csv.writer(csvFile, delimiter=',', quoting=csv.QUOTE_MINIMAL)
        valueNames = ["T{}".format(i) for i in range(0, max_cells-int(ceil(max_cells/2.0)))]
        ratioNames = ["R{}".format(i) for i in range(0, max_cells-int(ceil(max_cells/2.0)))]
        csvWriter.writerow(["File"] + valueNames + ratioNames)
        csvWriter.writerows(csv_rows)

dialog = InputDialog()
while dialog.isVisible():
    pass

if dialog.confirmed:
    print("Thresholds set:")
    print("Area:", dialog.area_thresh)
    print("Shape:", dialog.shape_thresh)
    print("Mean:", dialog.mean_thresh)
    print("Contrast:", dialog.contrast_thresh)
else:
    print("Input cancelled or invalid.")

# Create the file chooser
chooser = JFileChooser()
chooser.setFileSelectionMode(JFileChooser.DIRECTORIES_ONLY) # sets the selection to directories only

# Show the dialog window for the selection of the folder
result = chooser.showOpenDialog(None)

if result == JFileChooser.APPROVE_OPTION:
    selected_directory = chooser.getSelectedFile().getAbsolutePath() # full path
    directory_name = chooser.getSelectedFile().getName()  # directory's name only
    print("Selected input Directory:", selected_directory)
else:
    print("No directory selected.")

# Create the output folder in the input folder
output_folder = os.path.join(selected_directory, "output")

if os.path.exists(output_folder):
    JOptionPane.showMessageDialog(None, "The output folder already exists.\n{}\nPlease delete it before running the script again.".format(output_folder), "Error", JOptionPane.ERROR_MESSAGE)
    raise RuntimeError("Output folder already exists {}, please delete it.".format(output_folder))
os.makedirs(output_folder)

# Loop over the files present in the input folder
file_list = os.listdir(selected_directory)

for file_name in file_list:
    if file_name.endswith(".tif"):
        
        # create a path for the current file
        file_path = os.path.join(selected_directory, file_name)
        print file_path
        
        # Open the image using the ImageJ opener
        IJ.open(file_path)

        # You have to do the following to avoid errors with UTF8 chars generated in TrackMate that will mess with our Fiji Jython
        reload(sys)
        sys.setdefaultencoding('utf-8')

        # Get currently selected image
        imp = IJ.getImage()   	
        filename = imp.getTitle()  

        #----------------------------
        # Create the model object now
        #----------------------------

        # You have to create an empty model.
        model = Model()

        # Send all messages to ImageJ log window.
        model.setLogger(Logger.IJ_LOGGER)

        # Print tha name of the open file into ImageJ log window.
        model.getLogger().log( str(filename) )

        #------------------------
        # Prepare settings object
        #------------------------

        settings = Settings(imp)

        # Configure detector
        settings.detectorFactory = StarDistDetectorFactory()
        settings.detectorSettings["TARGET_CHANNEL"] = 1

        # Add filters on spots
        # Here 'true' takes everything ABOVE the area_thresh and shape_thresh values
        filter1 = FeatureFilter('AREA', dialog.area_thresh, True)
        settings.addSpotFilter(filter1)
        filter2 = FeatureFilter('CIRCULARITY', dialog.shape_thresh, True)
        settings.addSpotFilter(filter2)
        filter3 = FeatureFilter('MEAN_INTENSITY_CH1', dialog.mean_thresh, True)
        settings.addSpotFilter(filter3)
        filter4 = FeatureFilter('CONTRAST_CH1', dialog.contrast_thresh, True)
        settings.addSpotFilter(filter4)

        # Configure tracker
        settings.trackerFactory = SparseLAPTrackerFactory()
        settings.trackerSettings = settings.trackerFactory.getDefaultSettings()
        settings.trackerSettings['ALLOW_GAP_CLOSING'] = False
        settings.trackerSettings['ALLOW_TRACK_SPLITTING'] = False
        settings.trackerSettings['ALLOW_TRACK_MERGING'] = False
        settings.trackerSettings['LINKING_MAX_DISTANCE'] = 180.0

        # Add ALL the feature analyzers known to TrackMate. 
        # They will yield numerical features for the results, such as speed, mean intensity etc.
        settings.addAllAnalyzers()

        #-------------------
        # Instantiate plugin
        #-------------------

        trackmate = TrackMate(model, settings)

        #--------
        # Process
        #--------

        ok = trackmate.checkInput()
        if not ok:
            sys.exit(str(trackmate.getErrorMessage()))

        ok = trackmate.process()
        if not ok:
            sys.exit(str(trackmate.getErrorMessage()))

        #----------------
        # Display results
        #----------------

        # A selection.
        selectionModel = SelectionModel( model )

        # Read the default display settings.
        ds = DisplaySettingsIO.readUserDefault()

        displayer =  HyperStackDisplayer( model, selectionModel, imp, ds )
        displayer.render()
        displayer.refresh()

        # You might want to access only separate parts of the model.
        spots = model.getSpots()
        model.getLogger().log( str(spots) )

        # CLose the active image
        imp.close()
        
# Save the Log content into a txt file in the output folder
log_file = os.path.join(output_folder, directory_name+"_log.txt")
csv_file = os.path.join(output_folder, directory_name+".csv")

string_io = io.StringIO()
string_io.write(IJ.getLog())
output_string = string_io.getvalue()

with open(log_file, "w") as f:
    f.write(output_string)

parse_to_csv(output_string, csv_file)

# Close the Log window
log_window = WindowManager.getWindow("Log")
if isinstance(log_window, TextWindow):
    log_window.close()
    
# Display an end-of-macro message
JOptionPane.showMessageDialog(None, "Macro ended", "Information", JOptionPane.INFORMATION_MESSAGE)

