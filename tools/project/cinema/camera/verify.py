import argparse
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp
import json,hashlib
import cv2
import numpy as np
from common import WORK
work=out=WORK / "camera"
names=['v11_s01_daylight_entry_easter_egg','v11_screen1_lobby_nyxid','v11_screen1_lobby_ornn_heca','v11_screen2_arena_spatial','v11_screen2_arena_ops','v11_screen3_bay_nyxbot','v11_s07_sapphire_earth_ascent','v11_screen4_orbit_omega']
counts=[900,480,420,420,420,480,540,480]
names += ['m2_live_arena_return','m5_live_grand_return','m6_live_bay_coda']
counts += [1080,480,780]
DEEP_LOBBIES = {
    1: 'm03_screen1_lobby_nyxid_soul',
    2: 'm04_screen1_lobby_heca_fleet',
}
rows,cols,sub=14,24,8
h,w=rows*sub,cols*sub
v,u=np.mgrid[:h,:w]
u=(u+.5)/w
v=(v+.5)/h

def projection(y,src,quad,pad):
    cs=np.array(quad['corners'])
    if np.any(cs[:,2]>=1) or np.any(cs[:,2]<-1):return None
    a,b,c,d=cs[:,:2]
    # Winding reverses when the camera moves behind the emitting face.
    if np.linalg.det(np.array([b-a,d-a]))<=0:return None
    try:g,hg=np.linalg.solve(np.stack((b-c,d-c),axis=1),a-b+c-d)
    except np.linalg.LinAlgError:return None
    pu=(64+u*1920)/2048 if pad else u
    pv=(1+v*1080)/1083 if pad else v
    den=1+g*pu+hg*pv
    x=(a[0]+(b[0]-a[0]+g*b[0])*pu+(d[0]-a[0]+hg*d[0])*pv)/den-.5
    yy=(a[1]+(b[1]-a[1]+g*b[1])*pu+(d[1]-a[1]+hg*d[1])*pv)/den-.5
    inside=(x>1)&(x<1918)&(yy>1)&(yy<816)
    block=lambda z:z.reshape(rows,sub,cols,sub)
    ok=block(inside).all(axis=(1,3))
    if ok.sum()<rows*cols*.25:return None
    # Exclude minified planes where a measurement cell is smaller than one decoded pixel.
    dx1=x[:-1,1:]-x[:-1,:-1];dy1=yy[:-1,1:]-yy[:-1,:-1]
    dx2=x[1:,:-1]-x[:-1,:-1];dy2=yy[1:,:-1]-yy[:-1,:-1]
    area=abs(dx1*dy2-dx2*dy1)
    if area[inside[:-1,:-1]].sum()<1200:return None
    ix=np.clip(np.floor(x).astype(int),0,1918);iy=np.clip(np.floor(yy).astype(int),0,816)
    fx=(x-ix).clip(0,1);fy=(yy-iy).clip(0,1)
    pix=((1-fx)*y[iy,ix]+fx*y[iy,ix+1])*(1-fy)+((1-fx)*y[iy+1,ix]+fx*y[iy+1,ix+1])*fy
    act=block(pix).mean(axis=(1,3))[ok]
    ref=src[ok]
    if min(ref.std(),act.std())<1:return None
    return float(np.corrcoef(ref,act)[0,1])

def sha(file):
    with file.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def scene_delta(delta, previous, current):
    """Measure motion in the venue outside the video projected on its screens."""
    mask = np.zeros(delta.shape, dtype=np.uint8)
    for state in (previous, current):
        for screen in state['projected']:
            corners = np.asarray(screen['corners'])
            if not np.isfinite(corners).all() or np.any(abs(corners[:,2]) >= 1):
                continue
            screen_points = np.clip((corners[:,:2] - [.5, 1.5]) / 5, -32768, 32768)
            cv2.fillConvexPoly(mask, np.rint(screen_points).astype(np.int32), 1)
    outside = mask == 0
    return float(delta[outside].mean() if outside.mean() >= .1 else delta.mean())

def motion_spikes(values):
    spikes = []
    for index, value in enumerate(values):
        local = float(np.median(values[max(0,index-10):index+11]))
        if value > max(3,local*1.8) and value-local > 2:
            spikes.append({'frame':index+1,'delta':round(value,3),'local_median':round(local,3)})
    return spikes

def verify(idx, variant=None):
    directory = WORK/'deep-assets'/variant[:3] if variant else out
    name, n = (variant, 540) if variant else (names[idx], counts[idx])
    file = directory/(name+'.mp4')
    take_id = variant or idx
    take = json.loads((work/f'take-{take_id}.json').read_text())
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,avg_frame_rate,r_frame_rate,pix_fmt,codec_name,time_base,duration,nb_frames,color_space,color_range:frame=best_effort_timestamp','-of','json',file]))
    s,=meta['streams']
    assert (s['width'],s['height'],s['avg_frame_rate'],s['r_frame_rate'],s['codec_name'],s['pix_fmt'],int(s['nb_frames']),round(float(s['duration'])*30))==(1920,818,'30/1','30/1','h264','yuv420p',n,n)
    a,b=map(int,s['time_base'].split('/'));assert len(meta['frames'])==n and all(f['best_effort_timestamp']*a*30==i*b for i,f in enumerate(meta['frames']))
    states=take['states'];media=take['media']
    assert len(states)==n and all(st['deck']==[k%m['frames'] for m in media] for k,st in enumerate(states))
    assert len(set(st['framesDrawn'] for st in states))==n
    assert min(take['rig']['bars'])>=1 and take['rig']['flowers']==18
    quats=np.array([st['orientation'] for st in states])
    angles=np.rad2deg(2*np.arccos(np.clip(abs((quats[:-1]*quats[1:]).sum(1)),0,1)))
    ref=[]
    for m in media:
        if m['file'] == 'o1_stations_radar_cabin_galaxies.mp4':
            base = WORK/'live-ui'
        else:
            base = directory if variant else WORK/'decks'
        raw=sp.check_output(['ffmpeg','-v','error','-threads','3','-i',base/m['file'],'-vf',f'extractplanes=y,scale={w}:{h}:flags=area','-pix_fmt','gray','-f','rawvideo','pipe:1'])
        frames=np.frombuffer(raw,np.uint8).reshape(-1,rows,sub,cols,sub).mean(axis=(2,4))
        assert len(frames)==m['frames']
        ref.append(frames)
    black=[];dup=[];diff=[];venue_diff=[];cor=[{},{}];prev=None;small_prev=None;max_dark=0
    ff=sp.Popen(['ffmpeg','-v','error','-threads','4','-i',file,'-pix_fmt','yuv420p','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    for i,st in enumerate(states):
        frame=ff.stdout.read(1920*818*3//2);assert len(frame)==1920*818*3//2
        if frame==prev:dup.append(i)
        y=np.frombuffer(frame,np.uint8,1920*818).reshape(818,1920)
        dark=(y<=24).mean();max_dark=max(max_dark,float(dark))
        if dark>=.985:black.append(i)
        small=y[1:816].reshape(163,5,384,5).mean(axis=(1,3));prev=frame
        if i:
            delta=abs(small-small_prev)
            diff.append(float(delta.mean()))
            venue_diff.append(scene_delta(delta,states[i-1],st))
        small_prev=small
        for j,screen in enumerate(st['projected']):
            if (idx in (5,7) and j==0) or (idx==6 and st.get('phase')!='office'):continue
            source=1 if len(media)>1 and j==1 else 0
            value=projection(y,ref[source][st['deck'][source]],screen,idx not in (5,7) or j==0)
            if value is not None:cor[j][i]=value
    assert not ff.stdout.read(1) and ff.wait()==0
    spikes=motion_spikes(venue_diff)
    full_picture_spikes=motion_spikes(diff)
    def summarize(data):
        ks=list(data);vs=list(data.values())
        return dict(measured_frames=len(ks),intervals=intervals(ks),min=round(min(vs),5),median=round(float(np.median(vs)),5),lowest_frame=ks[int(np.argmin(vs))],below_080=intervals([k for k in ks if data[k]<.80])) if ks else None
    report={'file':file.name,'sha256':sha(file),'decoded_frames':n,'stream':s,'constant_30fps_pts':True,'audio_streams':0,'sources':media,'frame_indices_verified':n,'rig':take['rig'],'black_frames':black,'consecutive_duplicate_frames':dup,'isolated_motion_spikes':spikes,'max_dark_pixel_fraction':round(max_dark,6),'peak_camera_rotation_deg_per_frame':round(float(angles.max()),6),'screen_projection':{name:summarize(data) for name,data in zip(['lobby','broadcast'],cor)}}
    report['full_picture_motion_spikes']=full_picture_spikes
    if idx in (3,4):
        report['arena_focus_max_distance_m']=round(float(np.linalg.norm(np.array([s['eye'] for s in states])-[5.75,0,7.75],axis=1).max()),4)
    (work/f'qa-{take_id}.json').write_text(json.dumps(report,indent=2))
    if black or dup or spikes:
        raise ValueError(f'{file.name}: {len(black)} black frames, {len(dup)} duplicate frames, {len(spikes)} motion spikes')
    print(take_id,report['screen_projection'],'black',intervals(black),'dup',intervals(dup),'motion',spikes,'angle',report['peak_camera_rotation_deg_per_frame'],flush=True)
def intervals(ks):
    groups=[]
    for k in ks:
        if groups and k==groups[-1][1]+1:groups[-1][1]=k
        else:groups.append([k,k])
    return groups
def main(argv=None):
    parser = argparse.ArgumentParser(description='Verify the selected camera takes.')
    parser.add_argument('ids', type=int, nargs='*', metavar='ID')
    parser.add_argument('--deep-lobby', action='store_true')
    args = parser.parse_args(argv)
    if any(index not in range(len(names)) for index in args.ids):
        parser.error(f'IDs must be between 0 and {len(names)-1}')
    takes = [(index, None) for index in (args.ids or range(len(names)))]
    if args.deep_lobby:
        takes.extend(DEEP_LOBBIES.items())
    with ThreadPoolExecutor(max_workers=3) as executor:
        for task in [executor.submit(verify, *take) for take in takes]:
            task.result()


if __name__=='__main__':
    main()
