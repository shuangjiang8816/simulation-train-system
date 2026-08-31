一个完全基于python标准库的模拟列车运行系统<br>
优点：<br>
1.绝大部分数据由json文件提供，无需过多修改代码即可实现不同的模拟<br>
2.配置文件支持重载，运行速率支持tick命令调节<br>
<br>
部署方法：<br>
下载源代码<br>
删除main.py中的import reqeusts（如果你需要通过requests向其他进程报告数据的话当我没说）<br>
确保系统中存在python解释器<br>
python main.py
