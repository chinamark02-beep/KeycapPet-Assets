"""Independent projection tests. No staged build or LED layers needed."""
import unittest
import numpy as np
from led import camera_matrix, unproject


class ProjectionTest(unittest.TestCase):
    # Tilted off-axis camera. The depth denominator changes across both axes.
    perspective=np.array([
        [2.8,-.125,.015,315.],[-.036,-2.7,-1.9,145.],
        [.000325,-.00072,-.001,1.],
    ])

    def assert_roundtrip(self,M):
        rng=np.random.default_rng(100)
        for pose in range(7):
            xyz=rng.uniform([0,-135,-1.1],[415.05,0,10],(3000,3))
            xyz[:,2]-=.6*pose
            p=xyz@M[:,:3].T+M[:,3]
            uv=p[:,:2]/p[:,2,None]
            result=unproject(M,uv,xyz[:,2])
            np.testing.assert_allclose(result,xyz[:,:2],rtol=0,atol=1e-9)
        for z in [-7.49,-3.72]:
            xyz[:,2]=z
            p=xyz@M[:,:3].T+M[:,3]
            result=unproject(M,p[:,:2]/p[:,2,None],z)
            np.testing.assert_allclose(result,xyz[:,:2],rtol=0,atol=1e-9)

    def test_perspective(self):
        for scale in (1.,400.,.003):
            self.assert_roundtrip(camera_matrix({'matrix':scale*self.perspective},'typing'))

    def test_top(self):
        self.assert_roundtrip(camera_matrix({'matrix':self.perspective[:2]},'top'))

    def test_reject_affine_studio(self):
        for view in ('front','left','rear','typing'):
            with self.assertRaises(ValueError):
                camera_matrix({'matrix':self.perspective[:2]},view)

    def test_horizon(self):
        # Looking exactly along +y at z=0. A scanline through the camera
        # centre has no depth information. All other rays remain valid.
        M=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0]],dtype=float)
        xy=unproject(M,np.array([[.5,0.],[.5,1.]]),-10)
        self.assertTrue(np.isnan(xy[0]).all())
        np.testing.assert_allclose(xy[1],[5,10])


if __name__=='__main__':
    unittest.main()
