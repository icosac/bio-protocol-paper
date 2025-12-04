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

# Name: survival_analysis_no_loop
# Author: Michela Roccuzzo
# Affiliation:	Advanced Imaging Core facility (AICF) of CIBIO Department - University of Trento
# Date: 15/10/2025

# This automated pipeline, written in Jython (.py), quantifies neuronal survival over time. 
# The input consists of a pre-processed, single-channel, non–z-stack time-lapse image.
# The analysis is performed using the ImageJ TrackMate plugin with the StarDist detector extension.  
# The user specifies cell selection criteria based on the following parameters: area, circularity, mean intensity, and contrast.  

# After processing, the macro outputs:
# - the detected and filtered spots (cells) in the active image window.
# - a log file reporting, for each frame, the total number of detected spots (cells) and the number of visible (filtered) spots (cells).

# Requires: 
# 			-Trackmate-StarDist extension: https://imagej.net/plugins/trackmate/detectors/trackmate-stardist
#----------------------------


# Python standard libraries
import sys

# Java Swing GUI
from javax.swing import JFrame, JPanel, JLabel, JTextField, JButton, BoxLayout
from java.awt import Dimension
from java.awt.event import ActionListener

# ImageJ / Fiji
from ij import IJ, WindowManager

# TrackMate core
from fiji.plugin.trackmate import (
    Model, Settings, TrackMate, SelectionModel, Logger
)
from fiji.plugin.trackmate.stardist import StarDistDetectorFactory
from fiji.plugin.trackmate.tracking.jaqaman import SparseLAPTrackerFactory
from fiji.plugin.trackmate.gui.displaysettings import DisplaySettingsIO
import fiji.plugin.trackmate.visualization.hyperstack.HyperStackDisplayer as HyperStackDisplayer
import fiji.plugin.trackmate.features.FeatureFilter as FeatureFilter


# Spots selection criteria to be set by the user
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
    
# You have to do the following to avoid errors with UTF8 chars generated in 
# TrackMate that will mess with our Fiji Jython.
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
# TrackMate requires a trackerFactory by design, even if you don't use tracking, in order to maintain the integrity of its internal pipeline. 
# If you don't set it, the entire process will fail.
# There is no direct way to 'disable tracking' in TrackMate, but you can: set parameters that prevent linking (e.g., set maximum linking distances too small)
# Ignore the tracking results downstream
settings.trackerFactory = SparseLAPTrackerFactory()
settings.trackerSettings = settings.trackerFactory.getDefaultSettings()
settings.trackerSettings['ALLOW_GAP_CLOSING'] = False
settings.trackerSettings['ALLOW_TRACK_SPLITTING'] = False
settings.trackerSettings['ALLOW_TRACK_MERGING'] = False
settings.trackerSettings['LINKING_MAX_DISTANCE'] = 1.0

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
