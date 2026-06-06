# Access Globus from python

import os
import globus_sdk

def cron_script(target, project, transfer_client, src_ep_id):
 
    filepath = './%s_%s_dir_contents.txt' %(target, project)
    #print ("Creating %s..." %filepath)
    
    if (os.path.exists(filepath)):
        os.remove(filepath)
    f = open(filepath, 'w')
    
    src_main_dir='/~/Projections'
    dest_main_dir='/~/%s-%s/Projections' %(target, project)
    src_ice_sheet_dirs = []
    dest_ice_sheet_dirs = []
    for entry in transfer_client.operation_ls(src_ep_id, path=src_main_dir):
        if entry['name'] == 'AIS' or entry['name'] == 'GrIS':
            src_ice_sheet_dirs.append(src_main_dir+'/'+entry['name'] + '/output')
            dest_ice_sheet_dirs.append(dest_main_dir+'/'+entry['name'] + '/output')
    #print ('src_ice_sheet_dirs: ', src_ice_sheet_dirs)
    #print ('dest_ice_sheet_dirs: ', dest_ice_sheet_dirs)
    
    #start_time = time.time()
    
    # Current expected tree structure for the CCR and Thule target locations:
    # ice sheet model groups -> ice sheet models -> experiments -> .nc files
    try:
    
        num_icesheets = len(src_ice_sheet_dirs)
        for i in range(num_icesheets):
        #for ice_sheet_dir in source_ice_sheet_dirs:
        
            src_ice_sheet_dir = src_ice_sheet_dirs[i]
            dest_ice_sheet_dir = dest_ice_sheet_dirs[i]
            
            #print (dest_ice_sheet_dir)
            f.write(dest_ice_sheet_dir+'\n')
            
            model_grps = []
            
            for entry in transfer_client.operation_ls(src_ep_id, path=src_ice_sheet_dir): 
            
                #print ('entry: ', entry)
                if entry['type'] == 'dir':
                    model_grps.append(entry['name'])
            
            model_grps = sorted(model_grps, key=str.lower)
            #print (model_grps)
            
            for model_grp in model_grps:
                #print (model_grp)
                f.write(model_grp+'\n')
                    
            for model_grp in model_grps:
                
                src_model_grp_dir = os.path.join(src_ice_sheet_dir, model_grp)
                dest_model_grp_dir = os.path.join(dest_ice_sheet_dir, model_grp)
                
                #print (model_grp_dir)
                f.write(dest_model_grp_dir+'\n')
                    
                models = []
            
                for entry in transfer_client.operation_ls(src_ep_id, path=src_model_grp_dir): 
            
                    #print ('entry: ', entry)
                    if entry['type'] == 'dir':
                        models.append(entry['name'])
                        
                models = sorted(models, key=str.lower)
                #print ('models: ', models)
                
                for model in models:
                    #print (model)
                    f.write(model+'\n')
            
                # Note: Some model group dirs may contain exp dirs.
                # Note: Some model group dirs may contains both exp dirs and model dirs.
                # In these cases, the exp dirs are written to the model group dirs and the notebook handles,
                # see the notebook's mod_grp_update function for more information.
                
                for model in models:
            
                    src_model_dir = os.path.join(src_model_grp_dir, model)
                    dest_model_dir = os.path.join(dest_model_grp_dir, model)
                    
                    #print (model_dir)
                    f.write(dest_model_dir+'\n')
                    
                    exps = []
                    for entry in transfer_client.operation_ls(src_ep_id, path=src_model_dir): 
            
                        if entry['type'] == 'dir':
                            exps.append(entry['name'])
                        else:
                            if entry['name'].endswith('.nc'):
                               #print (entry['name'])
                               f.write(entry['name']+'\n')
                               
                    exps = sorted(exps, key=str.lower)
                    #print ('exps: ', exps)
                               
                    for exp in exps:
                        #print (exp)
                        f.write(exp+'\n')
    
                    for exp in exps:
                            
                        src_exp_dir = os.path.join(src_model_dir, exp)
                        dest_exp_dir = os.path.join(dest_model_dir, exp)
                        
                        #print (exp_dir)
                        f.write(dest_exp_dir+'\n')
                        
                        files = []
                        
                        for entry in transfer_client.operation_ls(src_ep_id, path=src_exp_dir): 
            
                            if entry['type'] == 'file':
                                if entry['name'].endswith('.nc'):
                                    files.append(entry['name'])
                            #else:
                                #print ('Unexpected dir in exp dir: %s' %exp_dir)
                               
                        files = sorted(files, key=str.lower)
                        #print ('files: ', files)
                                
                        for file in files:
                            #print (file)
                            f.write(file+'\n')
        f.close()
        return True
    
    except globus_sdk.GlobusAPIError as e:
    
        print ('\nERROR: cron_script:')
        print (str(e))
        return False
        
    except globus_sdk.NetworkError:
        
        print ('\nERROR: cron_script:')
        print ('Network Error')
        return False
                    
    except Exception as e:
    
        print ('\nERROR: cron_script:')
        print (str(e))
        return False
