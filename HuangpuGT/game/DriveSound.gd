extends RefCounted
## Procedural open-top drivetrain and stereo street ambience, 24 kHz.
const RATE:=24000
var rng:=RandomNumberGenerator.new()
var phase:=0.0
var revs:=900.0
var road:=Vector2.ZERO
var air:=Vector2.ZERO
var rumble:=Vector2.ZERO
var intake:=0.0
var load_factor:=.1
var outside:=1.0
var spray:=0.0
var rolling:=0.0

func _init():
    rng.seed=13279

func block(count:int, rpm:float, speed:float, throttle:bool, cabin:bool, rain:float,
        wet:float, highway:bool, traffic:Vector2)->PackedVector2Array:
    var out:=PackedVector2Array()
    out.resize(count)
    var rate:=clampf(absf(speed)/26.0,0,1.65)
    var load_target:=.91 if throttle else .16+.18*rate
    var exposure:=.57 if cabin else 1.
    for i in count:
        revs+=(rpm-revs)*.00089
        load_factor+=(load_target-load_factor)*.0013
        outside+=(exposure-outside)*.001
        rolling+=(rate-rolling)*.0008
        spray+=(rain*(.009+.024*rolling)+wet*.009*rolling-spray)*.00083
        var white:=Vector2(rng.randf_range(-1,1),rng.randf_range(-1,1))
        air+=(white-air)*.28
        road+=(air-road)*.085
        rumble+=(road-rumble)*.019
        intake+=(white.x+white.y-intake)*.091
        phase=wrapf(phase+TAU*(revs+9.*intake)/60./RATE,0,TAU*2)
        # Four firings per crank revolution, asymmetric bank pulses and induction.
        var fire:=sin(4.*phase)
        var motor:=.52*fire+.29*sin(2.*phase+1.3)+.19*sin(3.*phase+3.)+.14*sin(8.*phase+.45)
        motor+=.097*sin(1.5*phase)+.088*sin(3.5*phase)+.52*intake*(1.+.64*fire)
        var note:=tanh(motor*(.64+load_factor))*(.135+.10*load_factor)*(.55+.45*outside)
        var city:=rumble*(.098 if highway else .144)+(air-road)*traffic
        var tyres:=(road*.11+(air-road)*.045)*rolling
        var wind:=rumble*(.225 if highway else .169)*rolling*rolling
        var ambience:Vector2=city+tyres+wind+(white-air)*spray
        out[i]=Vector2.ONE*note+outside*ambience
    return out
