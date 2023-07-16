[PyQt5](https://pypi.org/project/PyQt5) is cross-platform GUI toolkit, a set of Python bindings for [Qt](https://en.wikipedia.org/wiki/Qt_(software)) v5.  

It is only **required** if you are running `bdedit` but it also provides a nice Matplotlib "backend" for the display of `bdsim` graphical blocks. For this reason, PyQt5 is not specified as a dependency for `bdsim` since the whole aim of `bdsim` is to do block diagrams with code not diagrams.

However, if you want to run `bdedit` you must have PyQt installed.
For most platforms installing PyQt5 is as simple as

```shell
pip install PyQt5
```

and you test your install by running

```shell
python bdsim/bdedit/pyqt5_hello.py
```

which results in the following popup

<img width="432" alt="Screenshot 2023-07-09 at 12 53 26 pm" src="https://github.com/petercorke/bdsim/assets/11801682/23c37fea-1852-4936-86cc-7d1c9983a107">

There are *lots* of online resources related to installing and debugging PyQt5, so **I will ignore GitHub Issues posted on this topic**.

# PyQt5 on Apple Silicon

PyQt5 is meant to be cross-platform but running on Apple Silicon is not quite so straightforward.  I found conflicting advice and solutions that didn't work. This is what worked for me:

```shell
brew install pyqt@5
```
and you need to have [brew](https://brew.sh) installed (if you don't use it already, it is a super convenient way to install
lots of tools from Linux world).

`brew` installs PyQt5 into a `site-packages` folder for each of Python 3.9, 3.10 and 3.11. If you are using an older version of Python it's probably time to upgrade.

This is not the `site-packages` folder used by `pip` or `conda` so you need to tell Python about it using an environment variable.
The exact path depends on where `brew` installs PyQt which you can find by asking `brew`

```shell
brew --prefix pyqt5
```

```
/opt/homebrew/opt/pyqt@5
``` 

To create the environment variable you need to use this path prefix and the version of Python you want this to work for. If you are using virtual environments it should be the version of Python installed into that environment. For example, for the path prefix above, using Python 3.9 and using tcsh/csh syntax the command is:

```Tcsh
setenv PYTHONPATH /opt/homebrew/opt/pyqt@5/lib/python3.9/site-packages
```
while a more generic approach would be

```Tcsh
setenv PYTHONPATH `brew --prefix pyqt@5`/lib/python3.9/site-packages
```

For bash, the command is:

```shell
export PYTHONPATH=/opt/homebrew/opt/pyqt@5/lib/python3.9/site-packages
```

Test your install by running

```shell
python bdsim/bdedit/pyqt5_hello.py
```

If you have issues check out the relevant online resources. **I will ignore GitHub Issues posted on this topic**.

Note: it may be possible to get `brew` to install into the Python package folder used by `pip` or `conda` but I don't know how to do that.