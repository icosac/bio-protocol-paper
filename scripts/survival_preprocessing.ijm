/*
Copyright (C) 2025 Paolo Vincenzo Fioretti, Michela Roccuzzo, Enrico Saccon, 
Maria Pennuto, Manuela Basso

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.

  	----------------------------
	SCRIPT DESCRIPTION
	----------------------------
	
Name: Survival_preprocessing
Author: Michela Roccuzzo
Affiliation: Advanced Imaging Core facility (AICF) of CIBIO Department - University of Trento
Date: 15/10/2025

This automated pipeline, written in the ImageJ macro language (.ijm), preprocesses and concatenates images from individual fields of view (FOVs) acquired at multiple time points.
Each FOV image contains one channel and no z-stack.
All time points for a given FOV must be stored in a single subfolder (subDir), and all subfolders should be placed within the main input directory (mainDir).
For each FOV, the script generates one concatenated image file (e.g., fov1_tp0 + fov1_tp1 + fov1_tp2). The name of each subDir is used as the name of its corresponding concatenated file.
Image preprocessing includes noise despeckling and grayscale morphological opening, performed using the MorphoLibJ plugin (parameters defined by the user).

Output: 	One output folder containing a concatenated image file for each subDir within the mainDir.

Requires: 	MorphoLibJ plugin: https://imagej.net/plugins/morpholibj
 	----------------------------
 */

//Function to close the specified image window
function clean(image){
	selectWindow(image);
	close();
}
//Function to save the currently open image in TIF format with a name that includes the folder name and a suffix indicating the "step" or stage of the process
function saveIntermediate(step){
	saveAs("Tiff", outputDir + folder + "_" + step);
	close();
}

mainDir = getDirectory("Select_input_folder");		//input folder, containing subfolders - each subfolder represents a set of images, such as all the time points for a specific field of view
mainList = getFileList(mainDir); 
outputDir = getDirectory ("Select_output_folder");	//output folder where the results will be saved (the concatenated files)

Dialog.create("Gray Scale Attribute Opening");
Dialog.addNumber("Area minimum value (px):", 500);
Dialog.show();
value = Dialog.getNumber();

for (i=0; i<mainList.length; i++) {			//loop over the folders that are present in the input folder 
     if(endsWith(mainList[i], "/")){		//skip files, process only folders
     	subDir = mainDir + mainList[i]; 
     	folder=File.getName(subDir);
		subList = getFileList(subDir); 
			for (j=0; j<subList.length; j++) { 		 //loop over the images that are present in the subfolders
				image=subList[j];
				path=subDir+image;
				open(path);
				title=getTitle();
					
				//Pre-processing steps
				run("Despeckle");
				run("Gray Scale Attribute Filtering", "operation=Opening attribute=Area minimum=value connectivity=4");
				
				//Rename with frame index
				rename(j+"tp");
				
				clean(title);
				}
		//Concatenate and save
		run("Concatenate...", "all_open open");
		saveIntermediate("concatenated");
		}
	}

showMessage("Macro completed successfully");
