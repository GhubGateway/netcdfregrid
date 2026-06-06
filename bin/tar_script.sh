#!/bin/bash -l

SUCCESS_EXIT_CODE=0
ERROR_EXIT_CODE=1

params=$@
IFS=' ' read -ra array <<< $params
job_num="${array[0]}"
out_dir="${array[1]}"
#echo "job_num: "$job_num
#echo "out_dir: "$out_dir

if [ -d $out_dir ]; then
    if [ "$(ls -A ${out_dir})" ]; then
        # $out_dir contains only *.nc files.
        # Estimated tar file size is checked before submitting this script,
        # checking the tar file size here makes the tar script take twice as long
        tar_file_name="${job_num}_archive.tar.gz"
        tar -C $out_dir -zcvf $tar_file_name .
        #exit ${SUCCESS_EXIT_CODE}
    else
        echo "${out_dir} directory is empty" >&2
        #exit ${ERROR_EXIT_CODE}
    fi
else
    echo "${out_dir} directory does not exist" >&2
    #exit ${ERROR_EXIT_CODE}
fi
