import shutil
import os




def move_to_new(cur_path, new_path):


    if not os.path.exists(cur_path) or not os.path.exists(new_path):
        return "Path(s) do not exist. Check paths."

    try:
        shutil.move(cur_path, new_path)
        return "Success"
        
        
    except Exception as e:
        return f"Problem: {e}"


    # testing git issue
        

      




