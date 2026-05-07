#include "mainwindow.h"
#include "ui_mainwindow.h"

MainWindow::MainWindow(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::MainWindow)
{
    ui->setupUi(this);
    ui->labelFreq->setText("1.000 KHz");
    ui->labelDuty->setText("50.000%");
    ui->pushButtonSnifferPWM->setCheckable(true);

    int DevNum = USB_ScanDevice(DevHandle);
    PWMSnifferChannelnum();
    for(int i=0;i<DevNum;i++){
        if(USB_OpenDevice(DevHandle[i])){
            for(int j=0;j<LIN_ChNum[i];j++){
                ui->comboBoxDevCh->addItem(QString("[%1][LIN%2]").arg(DevHandle[i],8,16,QChar('0')).arg(j+1).toUpper());
            }
        }
    }
}

MainWindow::~MainWindow()
{
    delete ui;
}

void MainWindow::PWMSnifferChannelnum()
{
    int DevNum = USB_ScanDevice(DevHandle);
    for(int i=0;i<DevNum;i++){
        QString DevPrefixNumber = QString("%1").arg(DevHandle[i],8,16,QChar('0')).left(2);
        if(DevPrefixNumber=="41"){
            LIN_ChNum[i] = 1;
        }else if(DevPrefixNumber=="46"||DevPrefixNumber=="54"||DevPrefixNumber=="55"){
            LIN_ChNum[i] = 4;
        }else{
            LIN_ChNum[i] = 2;
        }
    }
}

void MainWindow::on_pushButtonSnifferPWM_clicked(bool checked)
{
    QString HandleStr=ui->comboBoxDevCh->currentText();
    int start = HandleStr.indexOf("[");
    int end = HandleStr.indexOf("]");
    int CurrentHandle = HandleStr.mid(start+1,end-start-1).toUInt(NULL,16);
    int CurrentChannel = HandleStr.mid(HandleStr.indexOf("[LIN")+4,1).toUInt(NULL)-1;
    int TimePrecUs = ui->comboBoxTimePrecUs->currentText().remove(QString("us"), Qt::CaseInsensitive).toInt();//探测时间精度

    if(checked){
        ui->pushButtonSnifferPWM->setText("停止探测");
        ui->comboBoxDevCh->setEnabled(false);
        ui->comboBoxTimePrecUs->setEnabled(false);

        int ret = PWM_CAP_Init(CurrentHandle,CurrentChannel,TimePrecUs);//初始化
        if(ret != PWM_SUCCESS){
            QMessageBox::warning(this,tr("警告"),QString("初始化PWM%1监控失败！").arg(CurrentChannel+1));
            return;
        }
        GetMsgTimer = startTimer(100);
    }else{
        ui->pushButtonSnifferPWM->setText("探测PWM");
        ui->comboBoxDevCh->setEnabled(true);
        ui->comboBoxTimePrecUs->setEnabled(true);
        int ret = PWM_CAP_Stop(CurrentHandle,CurrentChannel);//停止探测
        if(ret != PWM_SUCCESS){
            QMessageBox::warning(this,tr("警告"),QString("关闭PWM%1监控失败！").arg(CurrentChannel+1));
            return;
        }
    }
}

void MainWindow::timerEvent(QTimerEvent *event)
{
    QString HandleStr=ui->comboBoxDevCh->currentText();
    int start = HandleStr.indexOf("[");
    int end = HandleStr.indexOf("]");
    int CurrentHandle = HandleStr.mid(start+1,end-start-1).toUInt(NULL,16);
    int CurrentChannel = HandleStr.mid(HandleStr.indexOf("[LIN")+4,1).toUInt(NULL)-1;
    int TimePrecUs = ui->comboBoxTimePrecUs->currentText().remove(QString("us"), Qt::CaseInsensitive).toInt();//探测时间精度
    if(ui->pushButtonSnifferPWM->text()=="停止探测"){
        if(event->timerId()==GetMsgTimer){
            //读取监控到的数据
            PWM_CAP_DATA PWMCapData;
            int ret = PWM_CAP_GetData(CurrentHandle,CurrentChannel,&PWMCapData);
            if(ret == PWM_SUCCESS){
                if (((PWMCapData.HighValue+PWMCapData.LowValue)>0)&&(PWMCapData.HighValue<0xFFFF)&&(PWMCapData.LowValue<0xFFFF)){
                    int intFreq = 1000000/((PWMCapData.HighValue+PWMCapData.LowValue)*TimePrecUs);
                    int intDuty = (100*PWMCapData.HighValue)/(PWMCapData.HighValue+PWMCapData.LowValue);
                    if(intFreq<1000){
                        ui->labelFreq->setText(QString("%1 Hz").arg(QString::number(float(intFreq),10,3)));
                    }else{
                        ui->labelFreq->setText(QString("%1 KHz").arg(QString::number(float(intFreq/1000.0),10,3)));
                    }
                    ui->labelDuty->setText(QString("%1 %").arg(QString::number(float(intDuty),10,3)));
                }
            }
        }
    }
}
