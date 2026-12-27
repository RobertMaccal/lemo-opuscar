"""the look of the dissolved drug, shared by every scene: small soft cyan orbs"""
import handkit as HK
def material(name='Mote',e=1.5,dull=False):
    m=HK.NT(name); lw=m.n('ShaderNodeLayerWeight',{'Blend':.5}).outputs['Facing']; core=m.M('POWER',m.M('SUBTRACT',1.,lw),2.2)
    col=m.n('ShaderNodeMix',{0:core,6:(.01,.28,.95,1),7:(.10,.62,1.,1)},data_type='RGBA').outputs[2]; st=m.M('ADD',e*.30,m.M('MULTIPLY',core,e))
    if dull: at=m.at('live').outputs['Fac']; col=m.n('ShaderNodeMix',{0:at,6:(.50,.20,.035,1),7:col},data_type='RGBA').outputs[2]; st=m.M('MULTIPLY',st,m.M('ADD',.22,m.M('MULTIPLY',at,.78)))
    em=m.n('ShaderNodeEmission',{0:col,1:st}).outputs[0]; al=m.M('MINIMUM',m.M('ADD',.10,m.M('MULTIPLY',core,1.6)),1.)
    m.out(m.n('ShaderNodeMixShader',{0:al,1:m.n('ShaderNodeBsdfTransparent').outputs[0],2:em}).outputs[0]); return m.m
