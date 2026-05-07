#include "mainwindow.h"
#include "ui_mainwindow.h"

MainWindow::MainWindow(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::MainWindow)
{
    ui->setupUi(this);
    ui->labelFreq->setText("1.000 KHz");
    ui->labelDuty->setText("50.000%");
    ui->pushButtonOutputPWM->setCheckable(true);

    int DevNum = USB_ScanDevice(DevHandle);
    PWMOutputChannelnum();
    for(int i=0;i<DevNum;i++){
        if(USB_OpenDevice(DevHandle[i])){
            for(int j=0;j<LIN_ChNum[i];j++){
                if(j<4){
                    ui->comboBoxDevCh->addItem(QString("[%1][LIN%2]").arg(DevHandle[i],8,16,QChar('0')).arg(j+1).toUpper());
                }
                else{
                    ui->comboBoxDevCh->addItem(QString("[%1][DO%2]").arg(DevHandle[i],8,16,QChar('0')).arg(j-4).toUpper());
                }
            }
        }
    }
}

MainWindow::~MainWindow()
{
    delete ui;
}

void MainWindow::PWMOutputChannelnum()
{
    int DevNum = USB_ScanDevice(DevHandle);
    for(int i=0;i<DevNum;i++){
        QString DevPrefixNumber = QString("%1").arg(DevHandle[i],8,16,QChar('0')).left(2);
        if(DevPrefixNumber=="41"){
            LIN_ChNum[i] = 1;
        }else if(DevPrefixNumber=="46"||DevPrefixNumber=="54"||DevPrefixNumber=="55"){
            LIN_ChNum[i] = 6;
        }else{
            LIN_ChNum[i] = 2;
        }
    }
}


void MainWindow::on_spinBoxOutputFreq_valueChanged(int arg1)
{
    ui->horizontalSliderOutputFreq->setValue(arg1);
    if(arg1<1000){
        ui->labelFreq->setText(QString("%1 Hz").arg(QString::number(float(arg1),10,3)));
    }else{
        ui->labelFreq->setText(QString("%1 KHz").arg(QString::number(float(arg1/1000.0),10,3)));
    }

    if(ui->pushButtonOutputPWM->text()=="关闭PWM"){
        QString HandleStr=ui->comboBoxDevCh->currentText();
        int start = HandleStr.indexOf("[");
        int end = HandleStr.indexOf("]");
        int CurrentHandle = HandleStr.mid(start+1,end-start-1).toUInt(NULL,16);
        int CurrentChannel = HandleStr.mid(HandleStr.indexOf("[LIN")+4,1).toUInt(NULL)-1;
        if(HandleStr.right(5)=="[DO0]"){
            CurrentChannel = 4;
        }else if(HandleStr.right(5)=="[DO1]"){
            CurrentChannel = 5;
        }
        int Freq = ui->spinBoxOutputFreq->value();
        int ret = PWM2_SetFrequency(CurrentHandle,CurrentChannel,Freq,100);
        if(ret != PWM_SUCCESS){
            QMessageBox::warning(this,tr("警告"),QString("PWM%1频率设置失败！").arg(CurrentChannel+1));
            return;
        }
    }
}

void MainWindow::on_horizontalSliderOutputFreq_valueChanged(int value)
{
    ui->spinBoxOutputFreq->setValue(value);
}

void MainWindow::on_spinBoxDuty_valueChanged(int arg1)
{
    ui->horizontalSliderDuty->setValue(arg1);
    on_comboBoxPolarity_currentIndexChanged(ui->comboBoxPolarity->currentIndex());

    //占空比
    if(ui->pushButtonOutputPWM->text()=="关闭PWM"){
        QString HandleStr=ui->comboBoxDevCh->currentText();
        int start = HandleStr.indexOf("[");
        int end = HandleStr.indexOf("]");
        int CurrentHandle = HandleStr.mid(start+1,end-start-1).toUInt(NULL,16);
        int CurrentChannel = HandleStr.mid(HandleStr.indexOf("[LIN")+4,1).toUInt(NULL)-1;
        if(HandleStr.right(5)=="[DO0]"){
            CurrentChannel = 4;
        }else if(HandleStr.right(5)=="[DO1]"){
            CurrentChannel = 5;
        }
        int Duty = ui->spinBoxDuty->value()/10;
        int ret = PWM2_SetDutyCycle(CurrentHandle,CurrentChannel,Duty);
        if(ret != PWM_SUCCESS){
            QMessageBox::warning(this,tr("警告"),QString("PWM%1占空比设置失败！").arg(CurrentChannel+1));
            return;
        }
    }
}

void MainWindow::on_horizontalSliderDuty_valueChanged(int value)
{
    ui->spinBoxDuty->setValue(value);
}

void MainWindow::on_pushButtonOutputPWM_clicked(bool checked)
{
    QString HandleStr=ui->comboBoxDevCh->currentText();
    int start = HandleStr.indexOf("[");
    int end = HandleStr.indexOf("]");
    int CurrentHandle = HandleStr.mid(start+1,end-start-1).toUInt(NULL,16);
    int CurrentChannel = HandleStr.mid(HandleStr.indexOf("[LIN")+4,1).toUInt(NULL)-1;
    if(HandleStr.right(5)=="[DO0]"){
        CurrentChannel = 4;
    }else if(HandleStr.right(5)=="[DO1]"){
        CurrentChannel = 5;
    }
    int Freq = ui->spinBoxOutputFreq->value();
    int Polarity = ui->comboBoxPolarity->currentIndex();
    int Duty = ui->spinBoxDuty->value()/10;
    int OutputVoltage = ui->comboBoxOutputVoltage->currentIndex();
    if(checked){
        ui->pushButtonOutputPWM->setText("关闭PWM");
        ui->comboBoxPolarity->setEnabled(false);
        ui->comboBoxDevCh->setEnabled(false);
        ui->comboBoxOutputVoltage->setEnabled(false);
        //初始化PWM，频率为1000Hz，占空比精度为1%，初始化占空比为50%
        int ret = PWM2_Init(CurrentHandle,CurrentChannel,Freq,Polarity,100,Duty);
        if(ret != PWM_SUCCESS){
            QMessageBox::warning(this,tr("警告"),QString("初始化PWM%1失败！").arg(CurrentChannel+1));
            return;
        }
        //设置输出电压
        ret = LIN_EX_CtrlPowerOut(CurrentHandle,CurrentChannel,OutputVoltage);
        if(ret != PWM_SUCCESS){
            QMessageBox::warning(this,tr("警告"),QString("PWM%1电压输出失败！").arg(CurrentChannel+1));
            return;
        }
        //输出PWM
        ret = PWM2_Start(CurrentHandle,CurrentChannel,0);
        if(ret != PWM_SUCCESS){
            QMessageBox::warning(this,tr("警告"),QString("输出PWM%1失败！").arg(CurrentChannel+1));
            return;
        }
    }else{
        ui->pushButtonOutputPWM->setText("输出PWM");
        ui->comboBoxPolarity->setEnabled(true);
        ui->comboBoxDevCh->setEnabled(true);
        ui->comboBoxOutputVoltage->setEnabled(true);
        int ret = PWM2_Stop(CurrentHandle,CurrentChannel);
        if(ret != PWM_SUCCESS){
            QMessageBox::warning(this,tr("警告"),QString("关闭PWM%1失败！").arg(CurrentChannel+1));
            return;
        }
    }
}


void MainWindow::on_comboBoxPolarity_currentIndexChanged(int index)
{
    int DutyValue = ui->spinBoxDuty->value();
    if(index){
        ui->labelDuty->setText(QString("%1 %").arg(QString::number(float((1000-DutyValue)/10.0),10,3)));
    }else{
        ui->labelDuty->setText(QString("%1 %").arg(QString::number(float(DutyValue/10.0),10,3)));
    }
}
