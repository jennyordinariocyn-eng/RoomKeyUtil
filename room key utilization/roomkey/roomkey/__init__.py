# roomkey/__init__.py
import pymysql

pymysql.version_info = (2, 2, 1, "final", 0)  # trick Django into thinking it's >= 2.2.1
pymysql.install_as_MySQLdb()
