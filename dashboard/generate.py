"""Generate a native ThingsBoard dashboard from official widget defaults.

No account access or external writes. Network reads only; committed output imports offline.
Schema reference: RSCH-20261101-0003. Upstream: Apache-2.0, ThingsBoard Authors.
"""
import copy
import json
import uuid
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = 'https://raw.githubusercontent.com/thingsboard/thingsboard/master/application/src/main/data/json/'
ALIAS = 'eab25daf-e089-44a4-b1f9-84fb5431b250'

def fetch(path):
    with urllib.request.urlopen(BASE + path, timeout=30) as response:
        return json.load(response)

def key(name, label, color='#2563eb', kind='timeseries'):
    return dict(name=name, label=label, color=color, type=kind, settings={})

def datasource(keys):
    return [dict(type='entity', entityAliasId=ALIAS, name='Environment monitor', dataKeys=keys)]

def main():
    reference = fetch('demo/dashboards/thermostats.json')
    templates = list(reference['configuration']['widgets'].values())
    value = fetch('system/widget_types/value_card.json')
    table = fetch('system/widget_types/timeseries_table.json')
    widgets, layout = {}, {}

    def add(widget, name, x, y, width, height):
        ident = str(uuid.uuid5(uuid.NAMESPACE_URL, 'env-monitor/' + name))
        widget = copy.deepcopy(widget)
        widget.update(id=ident, sizeX=width, sizeY=height, col=x, row=y)
        widget['config'].update(title=name, titleColor='#0f172a', borderRadius='12px', margin='0px')
        widgets[ident] = widget
        layout[ident] = dict(sizeX=width, sizeY=height, col=x, row=y, mobileOrder=len(widgets), mobileHeight=height)
        return widget['config']

    def card(name, telemetry, units, x, y, color, kind='timeseries', icon='sensors'):
        cfg = json.loads(value['descriptor']['defaultConfig'])
        cfg.update(datasources=datasource([key(telemetry, name, color, kind)]), units=units, decimals=1 if units else 0)
        cfg['settings'].update(icon=icon, showDate=True)
        cfg['settings']['iconColor']['color'] = color
        add(dict(typeFullFqn='system.'+value['fqn'], type='latest', config=cfg), name, x,y,8,4)

    card('Temperature', 'temperature', '°C', 0,0,'#ef6c38',icon='thermostat')
    card('Humidity', 'humidity', '%RH', 8,0,'#0284c7',icon='water_drop')
    card('Device online', 'active', '',16,0,'#059669','attribute','wifi')
    for title,telemetry,x,color,unit in [('Temperature history','temperature',0,'#ef6c38','°C'),('Humidity history','humidity',12,'#0284c7','%RH')]:
        template = next(w for w in templates if w.get('typeFullFqn')=='system.time_series_chart')
        cfg = add(template,title,x,4,12,7)
        for axis in cfg['settings'].get('yAxes',{}).values():
            axis['units']=unit
            axis['min']=None
        for threshold in cfg['settings'].get('thresholds',[]):
            threshold['units']=unit
        data_key=key(telemetry,title,color)
        # Continuous smoothed line (user preference); an offline interval is bridged by a straight segment.
        data_key['settings']={'type':'line','yAxisId':'default','showInLegend':True,'lineSettings':{'showLine':True,'step':False,'smooth':True,'lineWidth':2,'showPoints':False,'showPointLabel':False}}
        # Own timewindow: 30 s averages damp the DHT11 0.1-step jitter; the table keeps raw values.
        cfg.update(datasources=datasource([data_key]),useDashboardTimewindow=False,displayTimewindow=True,enableDataExport=True,units=unit,
                   timewindow=dict(displayValue='',selectedTab=0,realtime=dict(realtimeType=0,interval=30000,timewindowMs=900000),aggregation=dict(type='AVG',limit=2000)))
    cfg=json.loads(table['descriptor']['defaultConfig'])
    cfg.update(datasources=datasource([key('temperature','Temperature'),key('humidity','Humidity'),key('sensor_ok','Sensor valid'),key('time_ok','Time valid'),key('demo','Simulated data')]),useDashboardTimewindow=True,enableDataExport=True)
    add(dict(typeFullFqn='system.'+table['fqn'],type='timeseries',config=cfg),'Measurement history / CSV export',0,11,14,8)

    template=next(w for w in templates if 'update_multiple_attributes' in w.get('typeFullFqn',''))
    cfg=add(template,'Alarm thresholds',14,11,10,8)
    fields=[]
    for name,label,low,high in [('temperature_min','Low temperature (°C)',0,50),('temperature_max','High temperature (°C)',0,50),('humidity_min','Low humidity (%RH)',0,100),('humidity_max','High humidity (%RH)',0,100)]:
        item=key(name,label,kind='attribute')
        item['settings']={'dataKeyType':'server','dataKeyValueType':'double','required':True,'isEditable':'editable','dataKeyHidden':False,'step':1,'min':low,'max':high}
        fields.append(item)
    cfg.update(datasources=datasource(fields))
    cfg['settings'].update(showActionButtons=True,showResultMessage=True,widgetTitle='Alarm thresholds',groupTitle='ENV-MONITOR-01',fieldsInRow=1)

    template=next(w for w in templates if w.get('type')=='alarm')
    cfg=add(template,'Alarm history',0,19,24,7)
    cfg['alarmSource']['entityAliasId']=ALIAS
    cfg.update(useDashboardTimewindow=True)
    card('Sensor valid','sensor_ok','',0,26,'#059669')
    card('Time synchronized','time_ok','',8,26,'#7c3aed')
    card('Simulation mode','demo','',16,26,'#d97706')
    card('Relay (fan)','relay','',0,30,'#475569',icon='mode_fan')

    # Web relay control: shared attributes read by the ESP32 (firmware v0.3.0 and later).
    switch = fetch('system/widget_types/update_shared_boolean_attribute.json')
    for title,attribute,x,on,off in [('Manual control','relay_manual',8,'WEB control','AUTO by temperature'),('Relay switch','relay_on',16,'ON','OFF')]:
        cfg=json.loads(switch['descriptor']['defaultConfig'])
        cfg.update(datasources=datasource([key(attribute,title,kind='attribute')]))
        cfg['settings'].update(widgetTitle=title,trueValue=on,falseValue=off,showResultMessage=True)
        add(dict(typeFullFqn='system.'+switch['fqn'],type='latest',config=cfg),title,x,30,8,4)

    result=dict(title='ENV Monitor — AT89S52 + ESP32-C3',image=None,mobileHide=False,mobileOrder=0,
        configuration=dict(description='DHT11 / NTP / SSD1315 — One-device IoT monitoring',
            widgets=widgets,entityAliases={ALIAS:dict(id=ALIAS,alias='ENV-MONITOR-01',filter=dict(type='entityName',entityType='DEVICE',resolveMultiple=False,entityNameFilter='ENV-MONITOR-01'))},
            timewindow=dict(displayValue='',selectedTab=0,realtime=dict(realtimeType=0,interval=1000,timewindowMs=900000),aggregation=dict(type='NONE',limit=2000)),
            settings=dict(stateControllerId='entity',showTitle=True,showDashboardsSelect=False,showDashboardTimewindow=True,showDashboardExport=True,toolbarAlwaysOpen=True),
            states=dict(default=dict(name='Environment monitoring',root=True,layouts=dict(main=dict(widgets=layout,gridSettings=dict(columns=24,backgroundColor='#f1f5f9',margin=12,outerMargin=True,mobileRowHeight=55,layoutType='default')))))))
    (ROOT/'environment-monitor.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Generated {len(widgets)} native widgets; device name ENV-MONITOR-01')

if __name__=='__main__': main()
