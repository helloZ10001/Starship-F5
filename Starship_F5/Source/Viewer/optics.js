import * as T from 'three';

// Short-distance contact shadows computed in view space. No external post effects.
export function opticalPass(renderer){
    const gl=renderer.getContext();
    const ok=renderer.extensions.has('EXT_color_buffer_float')&&renderer.capabilities.isWebGL2;
    if(!ok)return null;
    const depth=new T.DepthTexture(1,1,T.UnsignedIntType);
    depth.minFilter=T.NearestFilter;depth.magFilter=T.NearestFilter;
    const samples=gl.getInternalformatParameter(gl.RENDERBUFFER,gl.RGBA16F,gl.SAMPLES);
    const rt=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:true,
                        depthTexture:depth,samples:samples?.includes(4)?4:0,stencilBuffer:false});
    const cam=new T.OrthographicCamera(-1,1,1,-1,0,2);cam.position.z=1;
    const pass=new T.Scene();
    const params={
        surface:{value:rt.texture},depthField:{value:depth},
        screen:{value:new T.Vector2()},origin:{value:new T.Vector2()},
        dRange:{value:new T.Vector3()},power:{value:1.23}
    };
    const m=new T.ShaderMaterial({
        uniforms:params,depthTest:false,depthWrite:false,toneMapped:true,
        vertexShader:`varying vec2 coords;
        void main(){coords=uv;gl_Position=vec4(position.xy,0.,1.);}`,
        fragmentShader:`
        uniform sampler2D surface,depthField;
        uniform vec2 screen,origin;
        uniform vec3 dRange;
        uniform float power;
        varying vec2 coords;

        float eyeZ(vec2 uv){
            float z=textureLod(depthField,uv,0.).r;
            return dRange.x/(1.-z*dRange.y);
        }
        vec3 spacePoint(vec2 uv){
            float z=eyeZ(uv);
            return z*vec3((uv-origin)*screen*dRange.z,-1.);
        }
        vec3 tangentAxis(vec3 center,vec2 stepUV){
            vec3 a=spacePoint(coords+stepUV)-center;
            vec3 b=center-spacePoint(coords-stepUV);
            return abs(a.z)<abs(b.z)?a:b;
        }
        float hash(vec2 p){return fract(52.982*fract(.06711056*p.x+.00583715*p.y));}
        float obscurance(vec3 center,float pix){
            vec3 dx=tangentAxis(center,vec2(1./screen.x,0.));
            vec3 dy=tangentAxis(center,vec2(0.,1./screen.y));
            vec3 n=normalize(cross(dx,dy));
            float phase=6.2831853*hash(gl_FragCoord.xy);
            vec2 d=vec2(cos(phase),sin(phase));
            mat2 rot=mat2(-.737369,.675490,-.675490,-.737369);
            float sum=0.;
            float radius=clamp(screen.y*.036,14.,54.);
            float limits=1./(pix*radius*2.38);
            for(int i=0;i<22;i++){
                float k=(float(i)+.5)/22.;
                float r=1.1+radius*k*k;
                d=rot*d;
                vec2 t=coords+d*(r/screen);
                vec3 delta=spacePoint(t)-center;
                float distance=max(length(delta),.01*pix);
                float contribution=clamp((dot(n,delta)-.29*pix)/distance-.063,0.,1.);
                sum+=contribution*(1.-smoothstep(.12,1.,distance*limits));
            }
            return pow(max(.09,1.-2.08*sum/22.),power);
        }
        void main(){
            vec4 s=texture2D(surface,coords);
            if(s.a<.002){gl_FragColor=vec4(0.);return;}
            vec3 center=spacePoint(coords);
            float ao=1.;
            if(s.a>.97&&-center.z<dRange.x/(1.-dRange.y)*.988){
                ao=obscurance(center,-center.z*dRange.z);
            }
            gl_FragColor=vec4(max(vec3(0.),s.rgb*(ao/s.a)),s.a);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
            vec3 c=gl_FragColor.rgb;
            c=clamp((c-.365)*1.085+.356,0.,1.);
            gl_FragColor.rgb=c*s.a;
        }`});
    pass.add(new T.Mesh(new T.PlaneGeometry(2,2),m));
    const size=new T.Vector2();
    return (scene,camera,view)=>{
        renderer.getDrawingBufferSize(size);
        if(size.x!==rt.width||size.y!==rt.height)rt.setSize(size.x,size.y);
        params.screen.value.copy(size);
        params.origin.value.set(view.cx/camera.view.fullWidth,1-view.cy/camera.view.fullHeight);
        params.dRange.value.set(camera.near,1-camera.near/camera.far,2*Math.tan(camera.fov*Math.PI/360)/(camera.zoom*size.y));
        renderer.setRenderTarget(rt);renderer.clear();renderer.render(scene,camera);
        renderer.setRenderTarget(null);renderer.render(pass,cam);
    };
}
