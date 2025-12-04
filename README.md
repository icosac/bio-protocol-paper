# High content in vitro survival assay of cortical neurons

Scripts file for the "High content in vitro survival assay of cortical neurons" paper on Bio-Protocol. 

## Index 

- [High content in vitro survival assay of cortical neurons](#high-content-in-vitro-survival-assay-of-cortical-neurons)
  - [Index](#index)
  - [Repository structure](#repository-structure)
  - [Installing Python](#installing-python)
    - [Windows](#windows)
    - [macOS](#macos)
    - [Ubuntu](#ubuntu)
  - [Installing Fiji](#installing-fiji)
  - [Running the folder script](#running-the-folder-script)
  - [Image preprocessing](#image-preprocessing)
  - [Cell Survival Analysis](#cell-survival-analysis)
    - [survival\_analysis\_no\_loop.py](#survival_analysis_no_looppy)
    - [survival\_analysis\_loop.py](#survival_analysis_looppy)
  - [Disclaimer](#disclaimer)
  - [License](#license)

## Repository structure

The repository contains the following files and folders:
- `README.md`: This file, containing instructions for installation and usage.
- `images/`: A folder containing images used in this README for illustration purposes.
- `scripts/`: A folder containing the Python scripts and Fiji macros used for image reordering, preprocessing, and survival analysis.
  - `reorder_starting_from_tx.py`: Python script to reorder images in folders starting from a specific treatment.
  - `Survival_preprocessing.ijm`: Fiji macro for preprocessing images before analysis.
  - `Survival_analysis_no_loop.py`: Fiji macro for testing and fine-tuning detection parameters on a single concatenated image.
  - `Survival_analysis_loop.py`: Fiji macro for batch processing multiple concatenated images for survival analysis.
- `LICENSE`: The GNU General Public License v3.0 under which this project is licensed.

In the following sections, you will find detailed instructions on how to install the necessary software and run the provided scripts and macros. The scripts will be referred to by their names as listed above, although they can be found in the `scripts/` folder.

## Installing Python

This code was developed and tested using Python 3.13. You can download and install Python from the official website: https://www.python.org/downloads/.

### Windows

1. Open the above website and from the list choose the 3.   13 version and click on "download". 
   <p align="center"><img alt="Python lists" src="images/python_lists.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>
2. In the new window, scroll down and click on the Windows installer to download the executable file.
   <p align="center"><img alt="Download OS installer" src="images/download_os_windows.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>
3. Scroll down until you find the "Download installer (MSIX)" button and click on it to download the installer.
   <p align="center"><img alt="Download installer" src="images/download_manager_windows.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>
4. Once downloaded, locate the installer file in your downloads folder (or in the folder where you saved it) and double-click to run it. It will probably be named something like "python-manager-25.1.msix".
   <ol type="A">
     <li>If a warning pops up about running an executable file, run it anyway.</li>
   </ol>
5. The previous step will open the installation manager. Click on the "Install" button to start the installation process. If instead of Install, you see "Reinstall", then Python is already installed on your computer. You can reinstall it again if you to ensure to have the correct version. Be warned that reinstalling will overwrite the current installation and some settings may be lost. 
   <p align="center"><img alt="Install Python" src="images/install_python_windows_1.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>

   <ol type="A">
     <li>This may open a shell window asking for permission to change a global setting on your computer and that it may require administrator privileges and rebooting. Press the `y` key on your keyboard and then press the Enter key to continue. You will be prompted with a Windows window asking if you want to allow "Python install manager" to make changes to your device. Click "Yes" to continue.  
       <p align="center"><img alt="Install Python permission" src="images/install_python_windows_2.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>
     </li>
     <li>If prompted about configuring the global shortcuts directory, press the `y` key and then press Enter to continue.  
       <p align="center"><img alt="Install Python shortcuts" src="images/install_python_windows_3.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>
     </li>
     <li>When prompted about not having the latest version of Python, press the `n` key and then press Enter to continue to maintain the current version (3.13).  
       <p align="center"><img alt="Install Python latest version" src="images/install_python_windows_4.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>
     </li>
     <li>Finally, when prompted about viewing the online help, press the `n` key and then press Enter to finish the installation. If you want to view the help, press the `y` key instead.</li>
   </ol>


### macOS

MacOS usually comes with Python pre-installed. 

### Ubuntu 

You can install Python 3.13 on Ubuntu by following these steps:
1. Open a terminal window.
2. Update the package list by running the command:
   ```sudo apt update```
3. Install the required dependencies by running the command:
   ```sudo apt install -y software-properties-common```
4. Add the deadsnakes PPA (Personal Package Archive) to your system by running the command:
   ```sudo add-apt-repository ppa:deadsnakes/ppa```
5. Update the package list again by running the command:
   ```sudo apt update```
6. Install Python 3.13 by running the command:
   ```sudo apt install -y python3.13```

## Installing Fiji

The software used to analyze the acquired images is the open-source platform Fiji (Fiji Is Just ImageJ), which can be installed from the official Fiji website at [Fiji.sc](https://fiji.sc/).      

Fiji is distributed as a portable application, so you don't need to run an installer. Simply download the archive, extract it to a folder of your choice, and run the "Fiji" executable inside the extracted folder.

<strong>IMPORTANT NOTE:</strong> if you are installing Fiji on Windows, it is strongly recommended to place the Fiji.app folder within your user directory (e.g., `C:\Users\[your name]\Fiji.app`) instead of system-wide locations like `C:\Program Files`. Storing the Fiji.app folder in protected directories may prevent it from updating, as Windows restricts write permissions in those areas.


## Running the folder script

As reported in the manuscript, the `reorder_starting_from_tx.py` script is used to reorder the images in the folders starting from a specific treatment. It expects file names that include the time (`-T<number>`), well (`_<Letter><Number>`), and site (`_S<number>`) so they can be regrouped into the structure `<output>/<Well>_S<Site>/T<Time>_<Well>_S<Site>.TIF`. Files inside folders containing the text “Test” are skipped. By default it scans the current folder and writes results into an `output` folder. To run this script, put the script inside the main folder containing all the images to be reordered. It will then reorganize files from time point-based folders in the input directory into FOV-based folders in the output directory as shown in the figure below:
<p align="center"><img alt="Reordering folder structure" src="images/folder_structure.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p

On Windows, navigate to the folder where the script is located, then do a right click in the folder and choose "Open in Terminal" from the context menu. In the terminal window that opens, run the following command:
```bash
python3 reorder_starting_from_tx.py
```
It should terminate without errors.

On macOS or Linux, open a terminal window, navigate to the folder where the script is located using the `cd` command, and run:

```bash
python3 reorder_starting_from_tx.py
```

The script works as follows:
1. It creates a list of all the images inside the main folder.
    <ol type="A">
     <li> Starting from the initial directory containing all the subfolders, it retrieves the names of all the files and folders within that folder. </li>
     <li> Checks if the name ends with ‘.TIF’ or ‘.tif’, indicating that it is an image file. If it does, then it is added to a list of files that must be moved. </li>
     <li> If the file is not a TIF file, then the script checks if the name corresponds to a directory. If it does, then the function restarts from point A.; otherwise, the filename is skipped completely. </li>
        After this function has finished, all the filenames that need to be moved have been inserted into a list, which will then be used as input for the second function, described hereafter.
    </ol>

2. It moves all the images into a more appropriate structure.
    <ol type="A">
     <li> For each image in the list, the script takes the filename. </li>
     <li> As mentioned in section D8 Image Analysis, the script matches the line with this pattern: 
     
     ```
     .*-[tT](?P<T>\d+).*_(?P<W>[A-Z]\d+)_[sS](?P<S>\d+)
     ```
     </li>
     <li> From this, the script extracts the necessary information regarding the time, the well, and the FOV in the well. </li>
     <li> These are then used to create folders in the form “well_FOV”, allowing for the reordering of images by well and field of view. For example, for the previous TIF image, the folder B02_S1 will be created if it does not exist. </li>
     <li> Finally, the images are moved to their corresponding folders, and their names are modified to contain only the necessary information. For instance, the previous example is moved to the folder B02_S1, and its name is changed to T0_B02_S1.TIF. </li>
    </ol>


## Image preprocessing

The “survival_preprocess” macro, written in the ImageJ macro language (.ijm), iterates through all images within each subfolder (referred to as subDir) of the input directory (referred to as mainDir). Each subfolder is expected to contain image acquisitions from a single field of view, captured at different time points of the experiment—e.g., the subfolder “B02_S1” will contain the fields of view: T0_B02_S1, T1_B02_S1, T2_B02_S1, and so on.

All images within a given subfolder are first preprocessed to enhance cell detection, then concatenated into a single image file. The macro automatically saves each concatenated image file as a TIF file in the designated output directory (referred to as outputDir). The name of each subfolder is preserved and used as the filename for its corresponding concatenated file. The following figure illustrates the folder structure for both input and output directories:
<p align="center"><img alt="Input and output folder structure" src="images/images_preprocessing.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>

Image preprocessing procedure:

1. Open the “survival_preprocess” macro file by dragging and dropping it onto the Fiji toolbar. This action launches the Script Editor with the macro code already loaded.
2. Click on the "Run" button in the Script Editor window to execute the macro.
3. Upon execution, a series of dialog windows will prompt the user to specify required parameters, such as:
   <ol type="A">
     <li>The mainDir (the input folder, containing subfolders - each subfolder represents a set of images, such as all the time points for a specific FOV).</li>
     <li>The outputDir (the output folder where the results will be saved - the concatenated stack).</li>
     <li>The minimum area value, measured in pixels (px), associated with the Gray Scale Attribute Opening step at line 56 of the code. The user can input a numeric value, with a default set to 500.  
       <p align="center"><img alt="Minimum area input" src="images/images_preprocessing_values.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>
     </li>
   </ol>

The code will autonomously perform the following steps:
1. For each subfolder found in the main input folder, the macro code checks whether it is indeed a folder.
2. Inside the subfolder:
   <ol type="A">
     <li>It opens each image.</li>
     <li>It applies Despeckle (a median filter that replaces each pixel with the median value in its 3 x 3 neighborhood) to remove salt and pepper noise from the image (https://imagej.net/ij/docs/menus/process.html).</li>
     <li>It applies Gray Scale Attribute Filtering with a morphological opening based on a minimum area of 500 pixels as the default value. It is a specific command of the MorphoLibJ plugin in Fiji that aims to remove components of the grayscale image based on a certain size criterion, rather than on intensity. We set up the Gray Scale Attribute Filtering steps using ”opening” as a morphological size operation and “area” (number of pixels) as an attribute.  
       <strong>Important note:</strong> the minimum value of the attribute, expressed in pixels, should be optimized for the images by the operator.
     </li>
     <li>It renames the image using the time point followed by "tp".  
       <p align="center"><img alt="Preprocessing example" src="images/images_preprocessing_example.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>
     </li>
     <li>It closes the original image.</li>
   </ol>

3. After processing all the images in the subfolder, it concatenates them into a TIF file and saves it with the suffix “_concatenated”.
4. Once the macro execution is complete, a message will be displayed indicating that the process has finished.


## Cell Survival Analysis

Two macros, “no_loop” and “loop”, are available for survival analysis. 
Developed in Jython (.py), both are fully automated tools intended to quantify neuronal survival over time using morphological and intensity-based criteria. Specifically, the macros use the pre-trained StarDistDetectorFactory segmentation model as detector within Fiji's TrackMate plugin, to segment single cells in the images. Please note that the TrackMate plugin does not require a separate download as it is already bundled with Fiji.

The “survival_analysis_no_loop” macro is designed for the initial setup phase, allowing the operator to test and fine-tune the detection parameters. It works on a single concatenated TIF file, which must be manually opened prior to execution. Once the analysis is complete, the macro will display the cells identified as "alive" at each time point with a colored overlay and will open a log window summarizing both the steps performed and the analysis results. This visual feedback enables the operator to assess the effectiveness of the chosen parameters. 

Specifically, the log file generated for each concatenated image analyzed reports, for every time point of the concatenated image (defined as frame 0, 1, 2, etc.), the “spots total”, corresponding to the total number of cells detected by the plugin, and the “visible” spots, corresponding only to the cells that meet the selection criteria defined by the operator. 

After the validation of the detection settings, the “survival_analysis_loop” macro can be used to automatically process all concatenated TIF files in an input folder. Typically, this folder corresponds to the output directory of the “survival_preprocess” macro, which contains preprocessed and concatenated images (each file representing one field of view across multiple time points).

### survival_analysis_no_loop.py

1. Open the concatenated TIF file that will be used for the analysis, by dragging and dropping it onto the Fiji toolbar.

2. Open the “survival_analysis_no_loop” macro file by dragging and dropping it onto the Fiji toolbar. This action will launch the Script Editor with the macro code loaded.

3. Click on the “Run” button in the Script Editor window to execute the macro.

4. The script will autonomously perform the following steps:
   <ol type="A">
     <li>Displays a window where the user enters four values using four separate text fields, one for each parameter (area, shape, mean intensity, and contrast).  
       <p align="center"><img alt="Survival analysis no loop parameters" src="images/survival_analysis_no_loop_parameters.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>
       <strong>Important note:</strong> the values provided above (Area > 501.84, Shape > 0.60, Mean intensity on channel 1 > 1993.62, Contrast on channel 1 > 0.11) are intended as guidelines and should be adjusted as needed based on the specific characteristics of the images.
     </li>
     <li>It creates a TrackMate model and utilizes the StarDistDetectorFactory, a deep-learning-based detector, to detect single cells.</li>
     <li>It applies the four user-defined filters (area, shape, mean intensity, and contrast) on the detected cells.</li>
     <li>Cell detection results are visualized in a hyperstack displayer. No interaction is required; display is part of the automated process (Figure 8).  
       <p align="center"><img alt="Survival analysis no loop display" src="images/survival_analysis_no_loop_example.png" style="display:block;margin:12px auto;vertical-align:middle;"/></p>
     </li>
     <li>For each concatenated file, the script logs the numbers of total and visible spots (cells) per frame.</li>
   </ol>


### survival_analysis_loop.py

1. Open the “survival_analysis_loop” macro file by dragging and dropping it onto the Fiji toolbar. This action will launch the Script Editor with the macro code loaded.

2. Click on the “Run” button in the Script Editor window to execute the macro.

3. Upon execution, the macro displays a window where the user enters four values using four separate text fields, one for each selection parameter (area, shape, mean intensity, and contrast) (refer to point J.2.1 4.a for further details).

4. Select the input directory via a GUI prompt.

5. The script automatically creates an output subfolder (named “output”) within the selected input directory, which serves as the designated location for storing the results generated during the analysis. 

**Important note:** no other folder named "output" should be present in the input folder. If the folder already exists, this instruction will raise an error (i.e. `OSError: [Errno 17] File exists: u'C:\\Data\\Experiment1\\output'`).

6. The script will autonomously perform the following steps, looping through all TIF files in the selected input folder:
   <ol type="A">
     <li>It opens each image.</li>
     <li>It creates a TrackMate model and utilizes the StarDistDetectorFactory, to detect single cells.</li>
     <li>It applies the four user-defined filters (area, shape, mean intensity, and contrast) to the detected cells.</li>
     <li>It closes all open images. Spot detection results are not displayed.</li>
     <li>It logs the total and the filtered (visible) number of spots (cells) at each time point, of each concatenated file.</li>
   </ol>

7. Once looped over all the images present in the input directory, the macro parses the information reported in the log file to extract image name and number of visible spots at each time point. Subsequently, calculates the ratio between the number of visible spots at each time point and the number of visible spots at T0. 

8. The results are summarized in a table where each row contains: the image name, the number of visible spots at each time point (T0, T1, T2, …), and the corresponding ratios (R0, R1, R2, …; with Rn = T0/Tn).

9. The table is saved as a .csv file named after the input directory, stored in the output folder. For example, if the input directory name is “images” and the output folder is “output”, the file “images.csv” will be created in the “output” folder.

10. The log file reporting the data about all the concatenated images present in the input directory is saved as well. This file is as well named after the input directory name (e.g., images_log.txt) and stored in the “output” folder.

11. Once the macro execution is complete, a message will be displayed indicating that the process has finished.


## Disclaimer

No responsibility is assumed by the author for any damage caused by following these instructions. Follow at your own risk.

## License

This project is licensed under the GNU General Public License v3.0. See `LICENSE` for the full text.
