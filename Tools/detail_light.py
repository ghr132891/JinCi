"""Low eastern sunlight, diffuse return from the court and local ambient occlusion."""
import unreal as u

def apply(actors):
    lights={a.get_actor_label():a for a in actors.get_all_level_actors() if a.get_actor_label() in ('Sun','Bounce','Fill','Haze')}
    assert len(lights)==4
    lights['Sun'].set_actor_rotation(u.Rotator(pitch=-27,yaw=28),False)
    sun=lights['Sun'].root_component
    sun.set_light_color(u.LinearColor(1,.843,.672,1))
    sun.set_intensity(6.78)
    sun.set_light_source_angle(1.47)
    for k,v in dict(shadow_bias=.36,shadow_slope_bias=.43,shadow_sharpen=.06,
                    dynamic_shadow_distance_movable_light=17100,dynamic_shadow_cascades=4,
                    cascade_distribution_exponent=2.24,cascade_transition_fraction=.19,
                    contact_shadow_length=.048).items():sun.set_editor_property(k,v)
    # The secondary light is angled upward, catching dentils and the underside of rafters.
    lights['Bounce'].set_actor_rotation(u.Rotator(pitch=24,yaw=-49),False)
    bounce=lights['Bounce'].root_component
    bounce.set_light_color(u.LinearColor(1,.886,.745,1))
    bounce.set_intensity(.79)
    sky=lights['Fill'].root_component
    sky.set_intensity(2.33)
    sky.set_editor_property('lower_hemisphere_color',u.LinearColor(.049,.043,.033,1))
    haze=lights['Haze'].root_component
    haze.set_fog_density(.036)
    haze.set_fog_height_falloff(.127)
    haze.set_start_distance(3190.)
    haze.set_editor_property('fog_inscattering_luminance',u.LinearColor(.232,.316,.408,1))
    a=actors.spawn_actor_from_class(u.PostProcessVolume,u.Vector(135.,0.,650.))
    a.set_actor_label('Court_Daylight')
    a.set_folder_path('07_Lighting')
    a.set_editor_property('unbound',True)
    settings=a.get_editor_property('settings')
    for name,value in dict(ambient_occlusion_intensity=.93,ambient_occlusion_quality=87.,
                           ambient_occlusion_radius_in_ws=True,ambient_occlusion_radius=86.,
                           ambient_occlusion_bias=1.75,ambient_occlusion_power=2.09,
                           color_saturation=u.Vector4(1,1,1,.946),
                           color_gain_shadows=u.Vector4(.992,1.012,1.032,1),
                           vignette_intensity=.268,film_toe=.5).items():
        settings.set_editor_property('override_'+name,True)
        settings.set_editor_property(name,value)
    a.set_editor_property('settings',settings)
    u.log('JC_DAYLIGHT light and postprocess ready')
