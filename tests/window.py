import ctypes as c

glfw = c.CDLL("libglfw.so.3")
assert glfw.glfwInit()
glfw.glfwCreateWindow.restype = c.c_void_p
window = c.c_void_p(glfw.glfwCreateWindow(640, 480, b"GLFW test", None, None))
assert window
glfw.glfwMakeContextCurrent(window)
glfw.glfwSetWindowPos(window, 100, 100)
glfw.glfwPollEvents()
assert not glfw.glfwGetError(None)
gl = c.CDLL("libGL.so.1")
gl.glGetString.restype = c.c_char_p
print(gl.glGetString(0x1F01))
glfw.glfwTerminate()
