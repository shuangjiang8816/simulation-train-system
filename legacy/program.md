为方便开发，所有站点/线路等全部采用编号载入到内存中，输出时调用映射字典转换成名称
要求：每个函数只能有一处return

info.json 存储列车可用编号,站点/线路编号名称映射关系
journey.json 存储线路信息
train.json 存储不同的火车类型以及座位占用

返回接口规范：
{"code":int,"message":str}

log列表规范：
{"type":str,"message":str}
解释：
将日志内容保存在统一的列表处，由主线程循环末尾统一处理
type代表日志类型（如info,error,debug），message代表信息