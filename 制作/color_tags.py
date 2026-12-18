def tagged(v):
    return all(v.get(k)=='bt709' for k in ['color_primaries','color_transfer','color_space']) and v.get('color_range')=='tv'
