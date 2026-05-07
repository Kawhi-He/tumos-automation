#include "mainwindow.h"
#include "ui_mainwindow.h"

MainWindow::MainWindow(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::MainWindow)
{
    ui->setupUi(this);
    int DevNum = USB_ScanDevice(DevHandle);
    LINChannelNum();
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

void MainWindow::LINChannelNum()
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

unsigned char MainWindow::LIN_CheckPID(unsigned char id)
{
    unsigned char PID;
    unsigned char P0;
    unsigned char P1;

    P0 = (((id)^(id>>1)^(id>>2)^(id>>4))&0x01)<<6;
    P1 = ((~((id>>1)^(id>>3)^(id>>4)^(id>>5)))&0x01)<<7;
    PID = id|P0|P1;

    return PID;
}

void MainWindow::on_pushButtonInit_clicked()
{
    if(!ui->comboBoxDevCh->currentText().isEmpty()){
        QString HandleStr=ui->comboBoxDevCh->currentText();
        int start = HandleStr.indexOf("[");
        int end = HandleStr.indexOf("]");
        int CurrentHandle = HandleStr.mid(start+1,end-start-1).toUInt(NULL,16);
        int CurrentChannel = HandleStr.mid(HandleStr.indexOf("[LIN")+4,1).toUInt(NULL)-1;
        unsigned int Baudrate = ui->comboBoxBaudrate->currentText().toInt();
        unsigned char MasterSalveMode = ui->comboBoxMSType->currentIndex();
        int ret = LIN_EX_Init(CurrentHandle,CurrentChannel,Baudrate,MasterSalveMode);
        if(ret != LIN_SUCCESS){
            QMessageBox::warning(this,tr("警告"),QString("初始化LIN%1失败！").arg(CurrentChannel+1));
            return;
        }
        GetMsgTimer = startTimer(100);
        QMessageBox::information(this,tr("消息"),QString("初始化LIN%1成功！").arg(CurrentChannel+1));
    }else{
        QMessageBox::warning(this,tr("警告"),tr("请连接设备"));
        return;
    }
}

void MainWindow::on_pushButtonScanDev_clicked()
{
    ui->comboBoxDevCh->clear();
    int DevNum = USB_ScanDevice(DevHandle);
    LINChannelNum();
    if(DevNum>0){
        for(int i=0;i<DevNum;i++){
            if(USB_OpenDevice(DevHandle[i])){
                for(int j=0;j<LIN_ChNum[i];j++){
                    ui->comboBoxDevCh->addItem(QString("[%1][LIN%2]").arg(DevHandle[i],8,16,QChar('0')).arg(j+1).toUpper());
                }
            }
        }
    }else{
        ui->comboBoxDevCh->clear();
        QMessageBox::warning(this,tr("警告"),tr("未扫描到设备"));
        return;
    }
}


void MainWindow::on_pushButtonClearRev_clicked()
{
    ui->textBrowser->clear();
}

void MainWindow::timerEvent(QTimerEvent *event)
{
    QString HandleStr=ui->comboBoxDevCh->currentText();
    int start = HandleStr.indexOf("[");
    int end = HandleStr.indexOf("]");
    int CurrentHandle = HandleStr.mid(start+1,end-start-1).toUInt(NULL,16);
    int CurrentChannel = HandleStr.mid(HandleStr.indexOf("[LIN")+4,1).toUInt(NULL)-1;
    if(event->timerId()==GetMsgTimer){
        LIN_EX_MSG LINRecvMsg[512];//缓冲区尽量大一点，防止溢出
        QString recvStr;
        int ret = LIN_EX_SlaveGetData(CurrentHandle,CurrentChannel,LINRecvMsg);
        if(ui->comboBoxMSType->currentIndex() == LIN_EX_SLAVE){
            ui->pushButtonSend->setEnabled(false);
            for(int i=0;i<ret;i++){
                recvStr = QString("SR: %1[%2]").arg(LINRecvMsg[i].PID&0x3F,2,16,QChar('0')).arg(LINRecvMsg[i].PID,2,16,QChar('0')).toUpper();
                for(int j=0;j<LINRecvMsg[i].DataLen;j++){
                    recvStr += QString(" %1").arg(LINRecvMsg[i].Data[j],2,16,QChar('0')).toUpper();
                }
                recvStr += QString("   [%1] %2  [%3:%4:%5.%6]").
                        arg(LINRecvMsg[i].Check,2,16,QChar('0')).toUpper().   //校验
                        arg(LINRecvMsg[i].CheckType==0?"标准":"增强").         //校验类型
                        arg((LINRecvMsg[i].Timestamp/36000000)%60).           //时间标识
                        arg((LINRecvMsg[i].Timestamp/600000)%60).
                        arg((LINRecvMsg[i].Timestamp/10000)%60).
                        arg((LINRecvMsg[i].Timestamp/10)%1000);
                ui->textBrowser->append(recvStr);
            }
        }
        else{
            ui->pushButtonSend->setEnabled(true);
        }
    }
}

void MainWindow::on_pushButtonSend_clicked()
{
    QString HandleStr=ui->comboBoxDevCh->currentText();
    int start = HandleStr.indexOf("[");
    int end = HandleStr.indexOf("]");
    int CurrentHandle = HandleStr.mid(start+1,end-start-1).toUInt(NULL,16);
    int CurrentChannel = HandleStr.mid(HandleStr.indexOf("[LIN")+4,1).toUInt(NULL)-1;

    LIN_EX_MSG LINSendMsg;
    unsigned char LINSendMsgID = ui->spinBoxID->value();
    LINSendMsg.PID = LIN_CheckPID(LINSendMsgID);
    LINSendMsg.Timestamp = 20;
    LINSendMsg.CheckType = ui->comboBoxCheckType->currentIndex();
    LINSendMsg.MsgType = LIN_EX_MSG_TYPE_MW;
    QDateTime curTime = QDateTime::currentDateTime();

    QString sendStr;
    sendStr += QString("MW: %1[%2]").arg(LINSendMsgID,2,16,QChar('0')).arg(LINSendMsg.PID,2,16,QChar('0')).toUpper();
    QStringList dataList = ui->lineEditData->text().simplified().split(" ");
    for(int i=0;i<qMin(8,dataList.length());i++){
        LINSendMsg.Data[i] = dataList.at(i).toUInt(NULL,16);
        sendStr += QString(" %1").arg(LINSendMsg.Data[i],2,16,QChar('0')).toUpper();
    }

    sendStr += QString("  %1  [%2]").arg(LINSendMsg.CheckType==0?"标准":"增强").arg(curTime.toString("hh:mm:ss:zzz"));
    int ret = LIN_EX_MasterWrite (CurrentHandle,CurrentChannel,LINSendMsg.PID,LINSendMsg.Data,qMin(8,dataList.length()),LINSendMsg.CheckType);
    if(ret != LIN_SUCCESS){
        QMessageBox::warning(this,tr("警告"),tr("发送LIN数据失败！"));
        return;
    }
    ui->textBrowser->append(sendStr);
    qDebug()<<sendStr;
}


