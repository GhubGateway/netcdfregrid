# Access Globus from python

import globus_sdk
import pandas as pd

# References:
# https://globus-sdk-python.readthedocs.io/_/downloads/en/stable/pdf/
# https://docs.globus.org/api/transfer/task_submit/#submit_transfer_task

# To monitor Globus activity:
# https://app.globus.org/activity

def file_transfer(target, globus_dest_dir, project, transfer_client, src_ep_id, dest_ep_id):
    
    try:
        
        # Currently, Thule-ISMIP6 has only the /~/Projections/Gris/output directory
        
        df = pd.read_csv('./arguments.csv')
        #print (df)
        
        dir_name = df['@@dir_name']
        #print (dir_name)
        file_name = df['@@file_name']
        #print (file_name)
         
        num_files = len(dir_name)
        
        #help (globus_sdk.TransferData)
        transfer_status = False
        
        # sync level set to checksum so if a file already exists at the destination,
        # it will only be transferred if the checksums differ.
        # skip_source_errors set to True to stop on file permission denied or file not found errors
        #print (transfer_data)
        transfer_data = globus_sdk.TransferData(transfer_client, src_ep_id, dest_ep_id, \
            sync_level='checksum', skip_source_errors=True, fail_on_quota_errors=True)
        #print (transfer_data)
        
        # Transfers are asyncronous.
        # Transfer in batch to allow for parallel transfers
        for i in range(num_files):
    
            src = '/~/Projections/GrIS/output/%s/%s' %(dir_name[i], file_name[i])
            dest = '/~/%s/%s-%s/Projections/GrIS/output/%s/%s' %(globus_dest_dir, target, project, dir_name[i], file_name[i])
            #print ('Transferring file from %s to %s...' %(src, dest))
        
            transfer_data.add_item(src, dest, recursive=False)
            
        transfer_response = transfer_client.submit_transfer(transfer_data)
        #print ('transfer_response: ', transfer_response)
        
        if transfer_response["code"] == "Accepted":
            
            task_id = transfer_response["task_id"]
            #print('task_id: ', task_id)

            # From testing, individual file transfers complete within 30 secs.
            # The most time to allow for serial transfers:
            timeout_secs = 60 * num_files
            #print ('timeout_secs: ', timeout_secs)
            
            transfer_client.task_wait(task_id, timeout=timeout_secs, polling_interval=10)
            transfer_response = transfer_client.get_task(task_id)
            #print ('transfer_response: ', transfer_response)
            status = transfer_response['status']
            
            if status == 'ACTIVE':
                # print ('Cancelling...')
                # Transfers should complete well within timeout secs.
                transfer_client.cancel_task(task_id)
                print ('\nERROR: file_transfer:')
                print ('Transfer cancelled after %d secs' %timeout_secs)
                
            else:
                subtasks_total = transfer_response['subtasks_total']
                #print ('subtasks_total: ', subtasks_total)
                subtasks_succeeded = transfer_response['subtasks_succeeded']
                #print ('subtasks_succeeded: ', subtasks_succeeded)
                subtasks_failed = subtasks_total - subtasks_succeeded
                #print ('subtasks_failed: ', subtasks_failed)
                if subtasks_failed == 0:
                    transfer_status = True
                else:
                    print ('\nERROR: file_transfer:')
                    subtasks_skipped_errors = transfer_response['subtasks_skipped_errors']
                    #print ('subtasks_skipped_errors: ', subtasks_skipped_errors)
                    if subtasks_skipped_errors > 0:
                          print ('File(s) permission denied or file not found')
        else:
            print ('\nERROR: file_transfer:')
            print ('Transfer not accepted')
    
    except globus_sdk.GlobusAPIError as e:
    
        print ('\nERROR: file_transfer:')
        print (str(e))
        
    except globus_sdk.NetworkError:
        
        print ('\nERROR: file_transfer:')
        print ('Network Error')
                    
    except Exception as e:
    
        print ('\nERROR: file_transfer:')
        print (str(e))
    
    if transfer_status == True:
        print ('file_transfer succeeded')
    else:
        print ('file_transfer failed')
    return transfer_status
