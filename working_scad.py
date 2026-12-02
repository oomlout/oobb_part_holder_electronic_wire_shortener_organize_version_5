import copy
import oobb
import yaml
import os
import scad_help

def main(**kwargs):
    make_scad(**kwargs)

def make_scad(**kwargs):
    typ = scad_help.get_typ(**kwargs)
    oomp_mode = "project"
    #oomp_mode = "oobb"
    filt = ""
    build_variables = scad_help.get_build_variables(typ, filter=filt)
    if True:
        kwargs.setdefault("filter", build_variables["filter"])
        kwargs.setdefault("save_type", build_variables["save_type"])
        kwargs.setdefault("navigation", build_variables["navigation"])
        kwargs.setdefault("overwrite", build_variables["overwrite"])
        kwargs.setdefault("modes", build_variables["modes"])
        kwargs["oomp_mode"] = oomp_mode
        kwargs["oomp_run"] = build_variables["oomp_run"]
    parts = get_parts(kwargs, oomp_mode)
    
    kwargs["parts"] = parts

    scad_help.make_parts(**kwargs)

    if kwargs["navigation"]:
        oobb_style = False  
        sort = scad_help.get_navigation_sort(oobb_style=oobb_style)
        scad_help.generate_navigation(sort=sort)

def get_parts(kwargs, oomp_mode):
    import working_cad
    parts = []    

    #load parts from parts/folder/working.yaml
    parts_directory = os.path.join(os.path.dirname(__file__), "parts")
    if not os.path.isdir(parts_directory):
        return parts

    for folder in os.listdir(parts_directory):
        folder_path = os.path.join(parts_directory, folder)
        if not os.path.isdir(folder_path):
            continue

        working_yaml_path = os.path.join(folder_path, "working.yaml")
        if not os.path.isfile(working_yaml_path):
            continue

        with open(working_yaml_path, "r", encoding="utf-8") as infile:
            loaded_part = yaml.safe_load(infile)

        if not isinstance(loaded_part, dict):
            continue

        oobb_details = loaded_part.get("oobb_details")
        if not isinstance(oobb_details, dict):
            continue

        if not working_cad.enabled(oobb_details, "scad"):
            continue
        part = loaded_part

        part_kwargs = copy.deepcopy(kwargs)
        part_kwargs.update(copy.deepcopy(loaded_part.get("kwargs", {})))
        part_kwargs.update(copy.deepcopy(oobb_details))
        for key in ("modes", "save_type", "overwrite", "filter", "navigation", "oomp_run"):
            if key in kwargs:
                part_kwargs[key] = copy.deepcopy(kwargs[key])
        part["kwargs"] = working_cad.geometry_parameters(part_kwargs)
        part["oobb_name"] = part.get("oobb_name", oobb_details.get("oobb_name", oobb_details.get("oobb_type", "default")))

        if oomp_mode == "oobb":
            part["kwargs"]["oomp_size"] = part["oobb_name"]

        parts.append(part)


    return parts

def get_base(thing, **kwargs):

    prepare_print = kwargs.get("prepare_print", False)
    width = kwargs.get("width", 1)
    height = kwargs.get("height", 1)
    depth = kwargs.get("depth", 3)                    
    rot = kwargs.get("rot", [0, 0, 0])
    pos = kwargs.get("pos", [0, 0, 0])
    extra = kwargs.get("extra", "")
    


    #add plate
    if True:
        p3 = copy.deepcopy(kwargs)
        p3["type"] = "positive"
        p3["shape"] = f"oobb_plate"    
        p3["depth"] = depth
        #p3["holes"] = True         uncomment to include default holes
        #p3["m"] = "#"
        pos1 = copy.deepcopy(pos)         
        p3["pos"] = pos1
        oobb.append_full(thing,**p3)
    
    #add holes seperate
    if True:
        p3 = copy.deepcopy(kwargs)
        p3["type"] = "p"
        p3["shape"] = f"oobb_holes"
        p3["both_holes"] = True  
        p3["depth"] = depth
        p3["holes"] = "perimeter"
        #p3["m"] = "#"
        pos1 = copy.deepcopy(pos)         
        p3["pos"] = pos1
        oobb.append_full(thing,**p3)

    #add a test screw_countersunk
    if True:
        p3 = copy.deepcopy(kwargs)
        p3["type"] = "p"
        p3["shape"] = f"screw_countersunk"
        p3["depth"] = depth
        p3["radius_name"] = "m3"
        pos1 = copy.deepcopy(pos)         
        pos1[2] += depth
        p3["pos"] = pos1
        p3["m"] = "#"
        oobb.append_full(thing,**p3)

    if prepare_print:
        scad_help.prepare_base_for_print(thing, pos, **kwargs)

def get_shortener_inline(thing, **kwargs):

    prepare_print = kwargs.get("prepare_print", False)
    width = kwargs.get("width", 1)
    height = kwargs.get("height", 1)
    depth = kwargs.get("depth", 3)                    
    rot = kwargs.get("rot", [0, 0, 0])
    pos = kwargs.get("pos", [0, 0, 0])
    extra = kwargs.get("extra", "")
    
    depth_plate = 3
    thickness_wall = 1.5
    depth_end_plate = 6
    wire_width = 7.5
    shift = (width + 2) * 15
    clearance = 0.5

    #add plate
    pieces = []   
    
    if True:
        #main
        if True:
            p3 = copy.deepcopy(kwargs)
            p3["type"] = "positive"
            p3["shape"] = f"oobb_plate"    
            p3["depth"] = depth_plate
            #p3["holes"] = True         uncomment to include default holes
            #p3["m"] = "#"
            pos1 = copy.deepcopy(pos)         
            p3["pos"] = pos1
            oobb.append_full(thing,**p3)
            p4 = copy.deepcopy(p3)
            pieces.append(copy.deepcopy(p3))
            #add beams to make sidewalls supported
            if True:
                p3 = copy.deepcopy(kwargs)
                p3["type"] = "positive"
                p3["shape"] = f"oobb_cube"
                wid = 3
                hei = (height * 15)-1 - 15
                dep = 3
                p3["depth"] = dep
                p3["width"] = wid
                p3["height"] = hei
                pos1 = copy.deepcopy(pos)
                pos1[2] += depth_plate
                shift_x = ((width * 15)-1)/2 - wid/2 - thickness_wall - clearance
                poss = []
                if True:
                    pos11 = copy.deepcopy(pos1)
                    pos11[0] += shift_x
                    poss.append(pos11)
                    pos12 = copy.deepcopy(pos1)
                    pos12[0] += -shift_x
                    poss.append(pos12)

                p3["pos"] = poss
                oobb.append_full(thing,**p3)
                #pieces.append(copy.deepcopy(p3))


        #end plates
        if True:
            p3 = copy.deepcopy(kwargs)
            p3["type"] = "positive"
            p3["shape"] = f"oobb_plate"    
            p3["depth"] = depth_end_plate
            wid = (width/2)- (wire_width/2/15)
            p3["width"] = wid
            p3["height"] = 1
            #p3["holes"] = True         uncomment to include default holes
            #p3["m"] = "#"
            pos1 = copy.deepcopy(pos)   
            pos1[2] += depth_plate
            poss = []
            if True:
                #ot half width then half width of the part
                shift_x = width/2*15 - wid / 2 * 15
                shift_y = (height-1) * 15 / 2
                pos11 = copy.deepcopy(pos1)
                pos11[0] += shift_x
                pos11[1] += shift_y
                poss.append(pos11)                
                pos12 = copy.deepcopy(pos1)
                pos12[0] += -shift_x
                pos12[1] += shift_y
                poss.append(pos12)
                pos13 = copy.deepcopy(pos1)
                pos13[0] += shift_x
                pos13[1] += -shift_y
                poss.append(pos13)
                pos14 = copy.deepcopy(pos1)
                pos14[0] += -shift_x
                pos14[1] += -shift_y
                poss.append(pos14)
            p3["pos"] = poss
            #p3["m"] = "#"
            oobb.append_full(thing,**p3)
            p4 = copy.deepcopy(p3)
            p4["height"] += (clearance*2)/15
            pieces.append(copy.deepcopy(p4))
            #add cube to square off the inside corner
            if True:
                p3 = copy.deepcopy(kwargs)
                p3["type"] = "positive"
                p3["shape"] = f"oobb_cube"
                wid = 5
                p3["width"] = 5
                p3["height"] = 6.5
                p3["depth"] = depth_end_plate
                pos1 = copy.deepcopy(pos)         
                pos1[2] += depth_plate
                poss = []
                if True:
                    shift_x = (width/2*15)-1/2 - wid / 2
                    shift_y=(height-1) * 15 / 2 - 7.5/2
                    pos11 = copy.deepcopy(pos1)
                    pos11[0] += shift_x
                    pos11[1] += shift_y
                    poss.append(pos11)
                    pos12 = copy.deepcopy(pos1)
                    pos12[0] += -shift_x
                    pos12[1] += -shift_y
                    poss.append(pos12) 
                    pos13 = copy.deepcopy(pos1)
                    pos13[0] += shift_x
                    pos13[1] += -shift_y
                    poss.append(pos13)
                    pos14 = copy.deepcopy(pos1)
                    pos14[0] += -shift_x
                    pos14[1] += shift_y
                    poss.append(pos14)
                p3["pos"] = poss
                p3["m"] = "#"
                oobb.append_full(thing,**p3)
                p4 = copy.deepcopy(p3)
                p4["width"] += (clearance*4)/15
                p4["height"] += (clearance*4)/15
                pieces.append(copy.deepcopy(p4))
            #add wire cutouts on end            
        
    
    
    
    #add holes seperate
    if True:
        p3 = copy.deepcopy(kwargs)
        p3["type"] = "p"
        p3["shape"] = f"oobb_holes"        
        p3["depth"] = depth
        p3["holes"] = ["single"]
        locs = [[1, 1], [width, 1], [1, height], [width, height]]
        p3["loc"] = locs
        p3["m"] = "#"
        pos1 = copy.deepcopy(pos)         
        p3["pos"] = pos1
        oobb.append_full(thing,**p3)
        pieces.append(copy.deepcopy(p3))

    #addwrap_piece
    if True:
        #base
        if True:
            p3 = copy.deepcopy(kwargs)
            p3["type"] = "positive"
            p3["shape"] = f"oobb_plate"
            p3["width"] = 1#width - 2
            if width == 3:
                p3["height"] = 2  - (clearance * 4)/15
            else:
                p3["height"] = 3  - (clearance * 4)/15
            p3["depth"] = depth - depth_plate - depth_plate - depth_plate
            pos1 = copy.deepcopy(pos)         
            pos1[0] += -shift
            pos1[2] += depth_plate
            p3["pos"] = pos1
            oobb.append_full(thing,**p3)
        #top_piece
        if True:
            p3 = copy.deepcopy(kwargs)
            p3["type"] = "positive"
            p3["shape"] = f"oobb_plate"
            p3["width"] = width - (thickness_wall/15)*2 - (clearance * 4)/15
            p3["height"] = height - 2 - (clearance * 4)/15
            p3["depth"] = depth_plate
            pos1 = copy.deepcopy(pos)         
            pos1[0] += -shift
            pos1[2] += depth - depth_plate -depth_plate
            p3["pos"] = pos1
            oobb.append_full(thing,**p3)
            p4 = copy.deepcopy(p3)
            dep = depth - depth_plate - depth_plate
            p4["depth"] = dep
            p4["height"] = (height-1.5)
            p4["pos"][0] += shift
            p4["pos"][2] += -dep + depth_plate
            pieces.append(copy.deepcopy(p4))
            p5 = copy.deepcopy(p4)
            p5["height"] = height - thickness_wall*2/15
            p5["depth"] = p5["depth"] - 5
            pieces.append(copy.deepcopy(p5))

    #make_lid
        
        for p in pieces:
            p["type"] = "negative"
            pos1 = copy.deepcopy(p["pos"])
            #if pos1 is a list of lists iterate through if not just add to 0
            if pos1 and isinstance(pos1[0], list):
                for po in pos1:
                    po[0] += shift
            else:
                pos1[0] += shift
            p["pos"] = pos1
            p["m"] = "#"
            oobb.append_full(thing,**p)
            lid_piece = copy.deepcopy(p)
        #add cutout in end for the wire
        if True:
            p3 = copy.deepcopy(kwargs)
            p3["type"] = "negative"
            p3["shape"] = f"oobb_cube"
            p3["width"] = 15 + wire_width
            p3["height"] = (height*15)-1
            p3["depth"] = depth_end_plate
            pos1 = copy.deepcopy(pos)
            pos1[0] += shift
            pos1[2] += depth_plate
            p3["pos"] = pos1
            p3["m"] = "#"
            oobb.append_full(thing,**p3)
        #add the solid top
        if True:
            p3 = copy.deepcopy(kwargs)
            p3["type"] = "positive"
            p3["shape"] = f"oobb_plate"
            p3["depth"] = depth
            pos1 = copy.deepcopy(pos)         
            pos1[0] += shift
            pos1[2] += 0
            p3["pos"] = pos1
            oobb.append_full(thing,**p3)


    

    #add a test screw_countersunk
    depth_screw = 25
    if True:
        p3 = copy.deepcopy(kwargs)
        p3["type"] = "negative"
        p3["shape"] = f"screw_countersunk"
        p3["depth"] = depth_screw
        p3["radius_name"] = "m3"
        pos1 = copy.deepcopy(pos)         
        pos1[2] += depth_screw
        poss = []
        if True:
            shift_y = 15
            pos11 = copy.deepcopy(pos1)
            pos11[1] += shift_y
            poss.append(pos11)
            pos12 = copy.deepcopy(pos1)
            pos12[1] -= shift_y
            poss.append(pos12)
            pos13 = copy.deepcopy(pos1)
            pos13[0] += -shift
            pos13[1] += shift_y
            poss.append(pos13)
            pos14 = copy.deepcopy(pos1)
            pos14[0] += -shift
            pos14[1] += -shift_y
            poss.append(pos14)
        p3["pos"] = poss
        p3["m"] = "#"
        p3["nut"] = True
        p3["overhang"] = True
        p3["clearance"] = "top"
        oobb.append_full(thing,**p3)
    #end socket_caps
    if True:
        p3 = copy.deepcopy(kwargs)
        p3["type"] = "negative"
        #oobb_screw_socket_cap
        p3["shape"] = f"oobb_screw_socket_cap"
        shift_z = 5
        p3["depth"] = depth-shift_z
        p3["radius_name"] = "m3"
        pos1 = copy.deepcopy(pos)         
        pos1[2] += depth - shift_z
        poss = []
        if True:
            shift_x = 15/2
            shift_y = (height-1)*15/2
            poss11 = copy.deepcopy(pos1)
            poss11[0] += shift_x
            poss11[1] += shift_y
            poss.append(poss11)
            poss12 = copy.deepcopy(pos1)
            poss12[0] += shift_x
            poss12[1] -= shift_y
            poss.append(poss12)
            poss13 = copy.deepcopy(pos1)
            poss13[0] -= shift_x
            poss13[1] += shift_y
            poss.append(poss13)
            poss14 = copy.deepcopy(pos1)
            poss14[0] -= shift_x
            poss14[1] -= shift_y
            poss.append(poss14)
            #add extra set to lid
            poss1 = copy.deepcopy(poss)
            for posz in poss1:   
                pos2 = copy.deepcopy(posz)
                pos2[0] += shift
                poss.append(pos2)
        p3["pos"] = poss
        p3["nut"] = True
        p3["overhang"] = True
        p3["clearance"] = "top"
        p3["m"] = "#"
        oobb.append_full(thing,**p3)
        

    if prepare_print:
        scad_help.prepare_base_for_print(thing, pos, **kwargs)

def get_hole_cover(thing, **kwargs):

    prepare_print = kwargs.get("prepare_print", False)
    width = kwargs.get("width", 1)
    height = kwargs.get("height", 1)
    depth = kwargs.get("depth", 3)                    
    rot = kwargs.get("rot", [0, 0, 0])
    pos = kwargs.get("pos", [0, 0, 0])
    extra = kwargs.get("extra", "")
    
    diameter = kwargs.get("diameter", 10)
    clearance = kwargs.get("clearance", 0.5)
    thickness_wall = 2
    depth_taper = 3
    depth_top = 2
    diameter_top_extra = 10
    radius_gap=6
    diameter_top_taper = 5

    #add cylinder
    p3 = copy.deepcopy(kwargs)
    p3["type"] = "positive"
    p3["shape"] = f"oobb_cylinder"    
    dep = depth - depth_taper 
    p3["depth"] = dep
    p3["radius"] = (diameter-clearance)/2
    #p3["m"] = "#"
    pos1 = copy.deepcopy(pos)         
    pos1[2] += depth_taper + dep/2
    p3["pos"] = pos1
    oobb.append_full(thing,**p3)
    
    #add cylinder taper using radius_1 and radius_2
    p3 = copy.deepcopy(kwargs)
    p3["type"] = "positive"
    p3["shape"] = f"oobb_cylinder"
    p3["depth"] = depth_taper
    p3["radius_2"] = (diameter-clearance)/2
    p3["radius_1"] = (diameter+clearance-thickness_wall)/2    
    #p3["m"] = "#"
    pos1 = copy.deepcopy(pos)
    pos1[2] += depth_taper/2
    p3["pos"] = pos1
    oobb.append_full(thing,**p3)

    #add top cylinder
    p3 = copy.deepcopy(kwargs)
    p3["type"] = "positive"
    p3["shape"] = f"oobb_cylinder"
    p3["depth"] = depth_top
    dia = diameter+diameter_top_extra
    p3["radius_2"] = (dia-diameter_top_taper)/2
    p3["radius_1"] = (dia)/2
    #p3["m"] = "#"
    pos1 = copy.deepcopy(pos)
    pos1[2] += depth-depth_top/2
    p3["pos"] = pos1
    oobb.append_full(thing,**p3)

    

    #add hole
    p3 = copy.deepcopy(kwargs)
    p3["type"] = "negative"
    p3["shape"] = f"oobb_cylinder"
    p3["depth"] = depth - depth_top/2
    p3["radius"] = (diameter+clearance-thickness_wall)/2    

    pos1 = copy.deepcopy(pos)
    pos1[2] += depth/2 - depth_top/2
    p3["pos"] = pos1
    #p3["m"] = "#"
    oobb.append_full(thing,**p3)

    
    #diameter_top 30
    #add hole_top
    diameter_top_hole = 30
    p3 = copy.deepcopy(kwargs)
    p3["type"] = "negative"
    p3["shape"] = f"oobb_cylinder"
    p3["depth"] = depth_top
    p3["radius"] = (diameter_top_hole)/2
    pos1 = copy.deepcopy(pos)
    pos1[2] += depth - depth_top/2

    p3["pos"] = pos1
    p3["m"] = "#"
    oobb.append_full(thing,**p3)

    pos1 = copy.deepcopy(pos)
    pos1[1] += 100



    if prepare_print:
        scad_help.prepare_base_for_print(thing, pos, **kwargs)

    
def get_plate(thing, **kwargs):

    prepare_print = kwargs.get("prepare_print", False)
    width = kwargs.get("width", 1)
    height = kwargs.get("height", 1)
    depth = kwargs.get("depth", 3)
    rot = kwargs.get("rot", [0, 0, 0])
    pos = kwargs.get("pos", [0, 0, 0])
    extra = kwargs.get("extra", "")



    #add plate
    if True:
        if width == 1 and height == 1:
            p3 = copy.deepcopy(kwargs)
            p3["type"] = "positive"
            p3["shape"] = f"oobb_plate"
            p3["depth"] = depth
            #p3["holes"] = True         uncomment to include default holes
            #p3["m"] = "#"
            pos1 = copy.deepcopy(pos)
            p3["pos"] = pos1
            oobb.append_full(thing,**p3)
        else:
            p3 = copy.deepcopy(kwargs)
            p3["type"] = "positive"
            p3["shape"] = f"oobb_rounded_rectangle_rounded"
            wid = (width *15)-1
            hei = (height *15)-1
            dep = depth
            size = [wid, hei, dep]
            p3["radius_rounded"] = 1.5
            p3["size"] = size
            #p3["holes"] = True         uncomment to include default holes
            #p3["m"] = "#"
            pos1 = copy.deepcopy(pos)
            p3["pos"] = pos1
            oobb.append_full(thing,**p3)

    #add holes seperate
    if True:
        p3 = copy.deepcopy(kwargs)
        p3["type"] = "p"
        p3["shape"] = f"oobb_holes"
        p3["both_holes"] = True
        p3["depth"] = depth
        p3["holes"] = "all"
        #p3["m"] = "#"
        pos1 = copy.deepcopy(pos)
        p3["pos"] = pos1
        oobb.append_full(thing,**p3)

    if prepare_print:
        scad_help.prepare_base_for_print(thing, pos, **kwargs)


if __name__ == '__main__':
    main()
