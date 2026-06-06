#!/bin/bash -l

# perform file regridding using CCR scratch directory

tool_alias_name=netcdfregrid
build_version=v1

# Where Lmod looks for custom easybuild modules
export CCR_CUSTOM_BUILD_PATHS=/projects/grid/ghub/Tools/${tool_alias_name}/${build_version}/easybuild
echo "CCR_CUSTOM_BUILD_PATHS: "$CCR_CUSTOM_BUILD_PATHS

#load cdo module for regridding
# See module spider cdo/1.7.1 for details
module load ccrsoft/2023.01
module load gcc/11.2.0
module load openmpi/4.1.1
module load cdo/1.7.1

echo "which cdo: "$(which cdo)

#retrieve job number and task number
IFS='_' read -ra job_info <<< $SLURM_JOB_NAME
#echo "${job_info[*]}"
job_num="${job_info[1]}"
task_num="${job_info[2]}"
# Code which enables this regrid task to update the
# Ghub /data/groups/ghub/tools/regrid/${project_name}_dir_contents.txt opts file.
# Disabled for now.
# See regrid.ipynb's start_regrid and update_opts_file functions for more information.
#exe_num="01"
#for task 1 only, run directory mapping script
#if [[ "$task_num" == *"$exe_num"* ]]; then 
    #bash cron_script.sh
#fi
echo "job_num: "$job_num
echo "task_num: "$task_num

IFS='_' read -ra job_info <<< $SLURM_JOBID
#echo "${job_info[*]}"
job_id="${job_info[0]}"
echo "job_id: "$job_id

#retrieve number of cores
IFS='_' read -ra job_info <<< $SLURM_NTASKS
#echo "${job_info[*]}"
numcores="${job_info[0]}"
#echo $numcores

#params variable set equal to list of parameters received by script
params=$@
#split params string based on spaces
IFS=' ' read -ra array <<< $params

#create variables for each parameter
#echo "${array[*]}"
target="${array[0]}"
globus_dest_dir="${array[1]}"
project_name="${array[2]}"
ice_sheet="${array[3]}"
dir_name="${array[4]}"
file_name="${array[5]}"
ingrid="${array[6]}"
outgrid="${array[7]}"
now="$(date +'%m-%d-%Y')"

# regrid.ipynb's job_summary and job_info functions looks in stdout.txt for $file_name
echo "file_name: "$file_name

#set initial pathways for input files, output files, and gridding files
if [ $target == "CCR" ]; then
    inpath="/projects/grid/ghub/${project_name}/Projections/${ice_sheet}/output"
else
    inpath="/vscratch/grp-ghub/regrid-tool/${globus_dest_dir}/${target}-${project_name}/Projections/${ice_sheet}/output"
fi

#set inpath based on ice sheet parameter
outpath="/vscratch/grp-ghub/regrid-tool"
gdfs="/projects/grid/ghub/${project_name}/Grids/${ice_sheet}/GDFs"

#set ingrid file and adjust ingrid size format to fit file name
inval=''
ingdf=''
if [ ${#ingrid} -eq 3 ]; then
    inval="0${ingrid:0:1}"
    ingdf="${gdfs}/grid_${project_name}_${ice_sheet}_${inval}000m.nc"
elif [ ${#ingrid} -eq 4 ]; then
    inval=${ingrid:0:2}
    ingdf="${gdfs}/grid_${project_name}_${ice_sheet}_${inval}000m.nc"
elif [ ${#ingrid} -eq 5 ]; then
    inval="00${ingrid:2:1}"
    ingdf="${gdfs}/grid_${project_name}_${ice_sheet}_${inval}00m.nc"
fi
#echo ${#ingrid}
#echo $inval
#echo $ingdf

#set outgrid file and adjust outgrid size format to fit file name
outval=''
outgdf=''
if [ ${#outgrid} -eq 3 ]; then
    outval="0${outgrid:0:1}"
    outgdf="${gdfs}/grid_${project_name}_${ice_sheet}_${outval}000m.nc"
elif [ ${#outgrid} -eq 4 ]; then
    outval=${outgrid:0:2}
    outgdf="${gdfs}/grid_${project_name}_${ice_sheet}_${outval}000m.nc"
elif [ ${#outgrid} -eq 5 ]; then
    outval="00${outgrid:2:1}"
    outgdf="${gdfs}/grid_${project_name}_${ice_sheet}_${outval}00m.nc"
fi
#echo ${#outgrid}
#echo $outval
#echo $outgdf

#set final infile path to specific file name
infile="${inpath}/${dir_name}/${file_name}"
#set out_dir path
out_dir="${outpath}/${now}_job${job_num}_${ingrid}to${outgrid}"
# regrid.ipynb's retrieval_info function looks in stdout.txt for $out_dir
echo "out_dir: "$out_dir
#if out_dir doesn't exist, create it in scratch
if [ ! -d $out_dir ]; then
    mkdir $out_dir
fi

#set outfile path using netCDF file naming convention
outfile="${out_dir}/${file_name}"

#execute regridding operation
if [ $numcores == "1" ]; then
   cdo remapycon,${outgdf} -setmisstoc,0 -setgrid,${ingdf} ${infile} ${outfile}
else
   cdo -P ${numcores} remapycon,${outgdf} -setmisstoc,0 -setgrid,${ingdf} ${infile} ${outfile}
fi

# Check if $outfile exists and is a file
if [ -f $outfile ]; then
    # Check file size greater than 0
    if [ -s $outfile ]; then
	    # Get an estimate of the size in bytes of this $file_name's tar file.
        #start_time=$SECONDS
        tar_file_size=$( tar -C $out_dir -zcf - $file_name | wc -c )
        #elapsed_time=$(( SECONDS - start_time ))
	    #echo $elapsed_time
    else
	    tar_file_size=0
    fi
else
    tar_file_size=0
fi
# regrid.ipynb's retrieval_info function looks in stdout.txt for $tar_file_size
echo "tar_file_size: "$tar_file_size

