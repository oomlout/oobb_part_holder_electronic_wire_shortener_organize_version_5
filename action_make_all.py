"""Populate parts and run SCAD, SolidCraft and the existing project actions."""

def main(**kwargs):
    kwargs["run_oomp_populate"] = True

    kwargs["run_oomp"] = True

    # The CorelDRAW desktop action is optional; normal builds are unattended.
    kwargs.setdefault("run_action", False)

    kwargs["run_scad"] = True
    # True: native recipe; False: off; "working_scad": share SCAD definitions.
    kwargs.setdefault("run_solidcraft", "working_scad")

    kwargs["run_svg"] = True

    kwargs["generate_stl"] = True
    kwargs["run_publication"] = True

    # Rebuild native CAD and all selected exports from the recipe every run.
    kwargs["export_extras"] = kwargs.get("export_extras", True)  # STEP and PNG previews.
    kwargs["export_stl"] = kwargs.get("export_stl", True)
    kwargs["verify_solidcraft"] = kwargs.get("verify_solidcraft", False)

    import working
    working.run(**kwargs)

if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--filter',default='')
    parser.add_argument('--slice',action='store_true',dest='slice_profiles')
    parser.add_argument('--no-native',action='store_false',dest='run_solidcraft',default=argparse.SUPPRESS)
    main(**vars(parser.parse_args()))
